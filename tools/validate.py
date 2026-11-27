#!/usr/bin/env python3
"""Validates a Sommatic AI solutions repository (Git Sync). CI runs it on every pull request; run it locally too.

Checks:
  1. Every folder with sommatic.json is a valid package and every resource it lists exists.
  2. Every resource is valid JSON, carries the `sommatic` header, and its kind and key match the manifest.
  3. Keys are unique across the repository.
  4. Every token (@@env.X@@, @@ref.X@@, @@secret.X@@) resolves in EVERY file under environments/.
  5. Every key has a physical id in every environment.
  6. No runtime fields (id, status, ...) are stored and no secret is written in plain text.

Fix mode (--fix) repairs what it can infer instead of failing:
  - normalizes the format of every JSON file (sorted keys, 2-space indent, trailing newline),
  - adds a missing `sommatic` header from the manifest, and corrects its kind and schema_version,
  - removes runtime fields,
  - adds missing `variables`, `resources` or `secrets` objects to environment files.
What it cannot infer (an undeclared token, a key without an id) stays an error that says what to add and where.

Usage:
  python3 tools/validate.py            # validate; exit code 0 = no errors (warnings do not fail)
  python3 tools/validate.py --fix      # repair, then validate
  python3 tools/validate.py --json     # machine-readable report for agents and CI
  python3 tools/validate.py --root DIR # validate another checkout

Docs: https://docs.sommatic.ai/en/git-sync/
"""
import argparse
import json
import pathlib
import re
import sys

TOKEN = re.compile(r'@@(env|ref|secret)\.([A-Za-z0-9_.\-]+)@@')
SECRET_PATTERNS = re.compile(
    r'(Basic\s+[A-Za-z0-9+/=]{16,}|Bearer\s+[A-Za-z0-9._\-]{24,}|sk-[A-Za-z0-9]{20,}|AccountKey=[A-Za-z0-9+/]{20,}|'
    r'SharedAccessSignature=[A-Za-z0-9%]{10,}|SharedAccessKey=[A-Za-z0-9+/]{10,}|[?&]sig=[A-Za-z0-9%]{20,}|'
    r'mongodb(\+srv)?://[^\s"\'<>]+:(?!<redacted>)[^\s"\'@<>]+@|'
    r'-----BEGIN [A-Z ]*PRIVATE KEY-----)')
PLACEHOLDER_ID = re.compile(r'-x{6,}$|REPLACE', re.IGNORECASE)
KINDS = {'workflows': 'workflow', 'knowledge': 'knowledge-resource'}
TOKEN_SECTIONS = {'env': 'variables', 'ref': 'resources', 'secret': 'secrets'}
ENVIRONMENT_FIELDS = ('name', 'branch', 'variables', 'resources', 'secrets')
MANIFEST_FIELDS = ('name', 'version', 'schema_version', 'resources')
RUNTIME_FIELDS = ('id', 'created', 'modified', 'status', 'execution_state', 'latest_version_id', 'version_counter')
SCHEMA_VERSION = '1.0'
IGNORED_DIRS = {'.git', '.github', 'node_modules', 'templates'}
TEXT_SUFFIXES = {'.json', '.md', '.py', '.js', '.mjs', '.sh', '.html', '.txt', '.yaml', '.yml', '.csv', '.env'}
DOCS = 'https://docs.sommatic.ai/en/git-sync'


class Report:
    def __init__(self, root):
        self.root = root
        self.errors = []
        self.warnings = []
        self.fixed = []

    def _entry(self, path, message, hint):
        file = str(path.relative_to(self.root)) if isinstance(path, pathlib.Path) else path
        return {'file': file, 'message': message, 'hint': hint}

    def error(self, path, message, hint=''):
        self.errors.append(self._entry(path, message, hint))

    def warning(self, path, message, hint=''):
        self.warnings.append(self._entry(path, message, hint))

    def fix(self, path, message):
        self.fixed.append(self._entry(path, message, ''))


def dump(data):
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + '\n'


def is_ignored(root, path):
    return bool(IGNORED_DIRS & set(path.relative_to(root).parts))


def load_json(path, report):
    try:
        text = path.read_text(encoding='utf-8')
        return text, json.loads(text)
    except Exception as error:  # noqa: BLE001 - any read or parse failure is reported, never raised
        report.error(path, f'invalid JSON ({error})', 'fix the syntax; the file must be a single JSON object')
        return None, None


def save_if_changed(path, text, data, report, reason):
    normalized = dump(data)
    if normalized == text:
        return
    path.write_text(normalized, encoding='utf-8')
    report.fix(path, reason)


def load_environments(root, report, fix):
    environments = {}
    folder = root / 'environments'
    for path in sorted(folder.glob('*.json')):
        text, doc = load_json(path, report)
        if doc is None:
            continue
        changes = []
        for field in ('variables', 'resources', 'secrets'):
            if fix and not isinstance(doc.get(field), dict):
                doc[field] = {}
                changes.append(f'added empty "{field}"')
        if fix:
            save_if_changed(path, text, doc, report, ', '.join(changes) or 'normalized format')
        for field in ENVIRONMENT_FIELDS:
            if field not in doc:
                report.error(path, f'missing field "{field}"', f'add "{field}" ({DOCS}/environments-and-tokens/)')
        for name, spec in (doc.get('secrets') or {}).items():
            if not isinstance(spec, dict) or spec.get('from') not in ('live', 'credential'):
                report.error(path, f'secret {name} needs "from": "live" or "credential"',
                             f'set "{name}": {{"from": "live"}} or {{"from": "credential", "id": "<credential id>"}}')
                continue
            if spec['from'] == 'credential' and not spec.get('id'):
                report.error(path, f'secret {name} reads a credential but has no "id"', 'add the credential id')
        placeholders = [
            f'{section}.{name}'
            for section in ('variables', 'resources')
            for name, value in (doc.get(section) or {}).items()
            if isinstance(value, str) and PLACEHOLDER_ID.search(value)
        ]
        placeholders += [
            f'secrets.{name}.id'
            for name, spec in (doc.get('secrets') or {}).items()
            if isinstance(spec, dict) and PLACEHOLDER_ID.search(str(spec.get('id', '')))
        ]
        if placeholders:
            report.warning(path, f'{len(placeholders)} placeholder value(s): {", ".join(placeholders)}',
                           'replace them with the real ids of this installation before the first apply')
        environments[path.stem] = doc
    if not environments:
        report.error('environments/', 'no environment file', 'add environments/dev.json and environments/prod.json')
    return environments


def check_header(path, doc, entry, label, report, fix):
    header = doc.get('sommatic')
    changes = []
    if fix and not isinstance(header, dict):
        header = {'key': entry.get('key'), 'kind': label, 'schema_version': SCHEMA_VERSION}
        doc['sommatic'] = header
        changes.append('added the sommatic header from the manifest')
    if fix and header.get('kind') != label:
        header['kind'] = label
        changes.append(f'set sommatic.kind to "{label}"')
    if fix and header.get('schema_version') != SCHEMA_VERSION:
        header['schema_version'] = SCHEMA_VERSION
        changes.append(f'set sommatic.schema_version to "{SCHEMA_VERSION}"')
    if fix and not header.get('key'):
        header['key'] = entry.get('key')
        changes.append('set sommatic.key from the manifest')
    removed = [field for field in RUNTIME_FIELDS if field in doc]
    if fix and removed:
        for field in removed:
            doc.pop(field)
        changes.append(f'removed runtime fields {", ".join(removed)}')
    header = header if isinstance(header, dict) else {}
    if header.get('kind') != label:
        report.error(path, f'sommatic.kind must be "{label}"', 'run tools/validate.py --fix')
    if header.get('schema_version') != SCHEMA_VERSION:
        report.error(path, f'sommatic.schema_version must be "{SCHEMA_VERSION}"', 'run tools/validate.py --fix')
    if header.get('key') != entry.get('key'):
        report.error(path, f'header key {header.get("key")!r} does not match the manifest key {entry.get("key")!r}',
                     'use the same key in both places; keys are stable, so prefer changing the file')
    for field in RUNTIME_FIELDS:
        if field in doc:
            report.error(path, f'runtime field "{field}" must not be stored', 'run tools/validate.py --fix')
    return changes


def check_tokens(path, text, environments, report):
    for family, name in sorted(set(TOKEN.findall(text))):
        section = TOKEN_SECTIONS[family]
        for env_name, env in environments.items():
            if name in (env.get(section) or {}):
                continue
            hint = f'add "{name}": "<value>" to {section} in environments/{env_name}.json'
            if family == 'secret':
                hint = f'add "{name}": {{"from": "live"}} (or a credential) to secrets in environments/{env_name}.json'
            report.error(path, f'@@{family}.{name}@@ is not declared in environments/{env_name}.json', hint)
    if '@@secret.REPLACE_ME@@' in text:
        report.error(path, '@@secret.REPLACE_ME@@ left by an export',
                     'rename it and declare the secret in every environment file')


def check_secrets(path, text, report):
    for match in SECRET_PATTERNS.finditer(text):
        report.error(path, f'possible plain-text secret ({match.group(0)[:10]}…)',
                     'store it as a Sommatic credential and reference it with a token')


def check_package(root, manifest_path, environments, keys, report, fix):
    text, manifest = load_json(manifest_path, report)
    if manifest is None:
        return
    if fix:
        save_if_changed(manifest_path, text, manifest, report, 'normalized format')
    for field in MANIFEST_FIELDS:
        if field not in manifest:
            report.error(manifest_path, f'missing "{field}"', f'see {DOCS}/packages/')
    if manifest.get('schema_version', SCHEMA_VERSION) != SCHEMA_VERSION:
        report.error(manifest_path, f'schema_version must be "{SCHEMA_VERSION}"')
    package = manifest_path.parent
    for section, label in KINDS.items():
        for entry in (manifest.get('resources') or {}).get(section, []):
            resource_path = package / entry.get('path', '')
            if not resource_path.is_file():
                report.error(manifest_path, f'{entry.get("key")} points to a missing file {entry.get("path")}',
                             'fix the path (relative to the package folder) or add the file')
                continue
            resource_text, doc = load_json(resource_path, report)
            if doc is None:
                continue
            changes = check_header(resource_path, doc, entry, label, report, fix)
            if fix:
                save_if_changed(resource_path, resource_text, doc, report, ', '.join(changes) or 'normalized format')
                resource_text = resource_path.read_text(encoding='utf-8')
            key = entry.get('key')
            if key in keys:
                report.error(resource_path, f'duplicated key {key} (also {keys[key]})', 'keys are unique per repo')
            keys[key] = str(resource_path.relative_to(root))
            check_tokens(resource_path, resource_text, environments, report)
            check_secrets(resource_path, resource_text, report)


def scan_other_files(root, report):
    scanned = 0
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root)
        if not path.is_file() or is_ignored(root, path) or relative.parts[0] == 'tools':
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.parent.name in {'workflows', 'knowledge'} and path.suffix == '.json':
            continue
        scanned += 1
        check_secrets(path, path.read_text(encoding='utf-8', errors='ignore'), report)
    return scanned


def validate(root, fix=False):
    report = Report(root)
    environments = load_environments(root, report, fix)
    keys = {}
    manifests = sorted(path for path in root.rglob('sommatic.json') if not is_ignored(root, path))
    if not manifests:
        report.error('.', 'no package (sommatic.json) found', f'see {DOCS}/packages/')
    for manifest_path in manifests:
        check_package(root, manifest_path, environments, keys, report, fix)
    for env_name, env in environments.items():
        for key in sorted(set(keys) - set(env.get('resources') or {})):
            report.error(f'environments/{env_name}.json', f'no id for {key}',
                         f'add "{key}": "<physical id in {env_name}>" to resources')
    scanned = scan_other_files(root, report)
    summary = {'packages': len(manifests), 'resources': len(keys), 'environments': len(environments),
               'files_scanned': scanned}
    return report, summary


def print_text(report, summary):
    for item in report.fixed:
        print(f'  fixed    {item["file"]}: {item["message"]}')
    for item in report.warnings:
        print(f'  warning  {item["file"]}: {item["message"]}' + (f' → {item["hint"]}' if item['hint'] else ''))
    for item in report.errors:
        print(f'  error    {item["file"]}: {item["message"]}' + (f' → {item["hint"]}' if item['hint'] else ''))
    counts = (f'{summary["packages"]} package(s), {summary["resources"]} resource(s), '
              f'{summary["environments"]} environment(s), {summary["files_scanned"]} other file(s) scanned')
    if report.errors:
        print(f'✗ {len(report.errors)} error(s), {len(report.warnings)} warning(s) · {counts}')
        print(f'  Help: {DOCS}/ · docs/troubleshooting.md')
        return
    print(f'✓ valid · {len(report.warnings)} warning(s) · {counts}')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Validate a Sommatic AI solutions repository.')
    parser.add_argument('--fix', action='store_true', help='repair format, headers and runtime fields, then validate')
    parser.add_argument('--json', action='store_true', help='print a JSON report')
    parser.add_argument('--root', default=str(pathlib.Path(__file__).resolve().parent.parent), help='repository root')
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root).resolve()
    report, summary = validate(root, fix=args.fix)
    if args.json:
        print(json.dumps({'ok': not report.errors, 'summary': summary, 'errors': report.errors,
                          'warnings': report.warnings, 'fixed': report.fixed}, indent=2, ensure_ascii=False))
    else:
        print_text(report, summary)
    return 1 if report.errors else 0


if __name__ == '__main__':
    sys.exit(main())
