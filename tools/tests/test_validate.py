"""Tests for tools/validate.py. Run: python3 -m unittest discover -s tools/tests"""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent.parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import validate  # noqa: E402

INTAKE = 'support/workflows/intake.json'
TAXONOMY = 'support/knowledge/taxonomy.json'


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        for name in ('environments', 'support', 'shared'):
            shutil.copytree(REPO / name, self.root / name)

    def tearDown(self):
        shutil.rmtree(self.root)

    def read(self, relative):
        return json.loads((self.root / relative).read_text(encoding='utf-8'))

    def write(self, relative, data, raw=False):
        text = data if raw else json.dumps(data, indent=2, sort_keys=True) + '\n'
        (self.root / relative).write_text(text, encoding='utf-8')

    def run_validate(self, fix=False):
        report, _ = validate.validate(self.root, fix=fix)
        return report

    def assert_error(self, report, fragment):
        messages = [f'{item["file"]}: {item["message"]}' for item in report.errors]
        self.assertTrue(any(fragment in message for message in messages), f'{fragment!r} not in {messages}')

    def test_template_is_valid(self):
        report = self.run_validate()
        self.assertEqual(report.errors, [])

    def test_header_key_must_match_manifest(self):
        doc = self.read(INTAKE)
        doc['sommatic']['key'] = 'support.other'
        self.write(INTAKE, doc)
        self.assert_error(self.run_validate(), "does not match the manifest key 'support.intake'")

    def test_runtime_field_is_rejected(self):
        doc = self.read(INTAKE)
        doc['id'] = 'wf-flow-definition-123'
        self.write(INTAKE, doc)
        self.assert_error(self.run_validate(), 'runtime field "id"')

    def test_undeclared_token_names_the_fix(self):
        doc = self.read(INTAKE)
        doc['description'] = 'Uses @@env.MISSING_VALUE@@'
        self.write(INTAKE, doc)
        report = self.run_validate()
        self.assert_error(report, '@@env.MISSING_VALUE@@ is not declared in environments/dev.json')
        self.assertTrue(any('add "MISSING_VALUE"' in item['hint'] for item in report.errors))

    def test_key_without_id_in_an_environment(self):
        env = self.read('environments/prod.json')
        env['resources'].pop('support.intake')
        self.write('environments/prod.json', env)
        self.assert_error(self.run_validate(), 'environments/prod.json: no id for support.intake')

    def test_plain_text_secret_is_rejected(self):
        doc = self.read(INTAKE)
        doc['description'] = 'Bearer abcdefghijklmnopqrstuvwxyz0123456789'
        self.write(INTAKE, doc)
        self.assert_error(self.run_validate(), 'possible plain-text secret')

    def test_replace_me_secret_is_rejected(self):
        doc = self.read(INTAKE)
        doc['draft_nodes'][0]['config']['auth_config']['secret'] = '@@secret.REPLACE_ME@@'
        self.write(INTAKE, doc)
        self.assert_error(self.run_validate(), '@@secret.REPLACE_ME@@ left by an export')

    def test_invalid_json_is_reported(self):
        self.write(TAXONOMY, '{ "name": ', raw=True)
        self.assert_error(self.run_validate(), 'invalid JSON')

    def test_duplicated_key_is_rejected(self):
        manifest = self.read('shared/sommatic.json')
        manifest['resources']['workflows'][0]['key'] = 'support.intake'
        self.write('shared/sommatic.json', manifest)
        self.assert_error(self.run_validate(), 'duplicated key support.intake')

    def test_fix_repairs_header_runtime_fields_and_format(self):
        doc = self.read(INTAKE)
        doc.pop('sommatic')
        doc['status'] = {'id': 1, 'name': 'active'}
        doc['version_counter'] = 4
        self.write(INTAKE, json.dumps(doc, indent=4), raw=True)
        knowledge = self.read(TAXONOMY)
        knowledge['sommatic']['kind'] = 'workflow'
        self.write(TAXONOMY, knowledge)

        report = self.run_validate(fix=True)

        self.assertEqual(report.errors, [])
        fixed = self.read(INTAKE)
        self.assertEqual(fixed['sommatic'], {'key': 'support.intake', 'kind': 'workflow', 'schema_version': '1.0'})
        self.assertNotIn('status', fixed)
        self.assertNotIn('version_counter', fixed)
        self.assertEqual(self.read(TAXONOMY)['sommatic']['kind'], 'knowledge-resource')
        self.assertEqual((self.root / INTAKE).read_text(encoding='utf-8'), validate.dump(fixed))

    def test_fix_adds_missing_environment_sections(self):
        env = self.read('environments/dev.json')
        env.pop('secrets')
        env['secrets'] = {}
        self.write('environments/dev.json', env)
        report = self.run_validate()
        self.assert_error(report, '@@secret.SUPPORT_WEBHOOK_TOKEN@@ is not declared in environments/dev.json')

        env.pop('secrets')
        self.write('environments/dev.json', env)
        self.run_validate(fix=True)
        self.assertEqual(self.read('environments/dev.json')['secrets'], {})

    def test_fix_is_idempotent(self):
        self.run_validate(fix=True)
        second = self.run_validate(fix=True)
        self.assertEqual(second.fixed, [])


if __name__ == '__main__':
    unittest.main()
