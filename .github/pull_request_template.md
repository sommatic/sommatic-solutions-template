## What changes

<!-- Packages and resources touched (by key, for example support.intake) and why. -->

## Type of change

- [ ] MAJOR (changes the contract between workflows or the expected behavior)
- [ ] MINOR (adds compatible behavior)
- [ ] PATCH (fixes without changing the contract)

## How it was tested

<!-- Installation, cases, execution ids. Paste the preview summary (commit, changed nodes and fields). -->

## Checklist

- [ ] `python3 tools/validate.py` passes locally (run `--fix` first).
- [ ] No installation value is literal: ids, hosts and credentials are `@@env.*@@` / `@@ref.*@@` tokens.
- [ ] No secret in the diff.
- [ ] New variables, secrets or keys are declared in every `environments/*.json`.
- [ ] `CHANGELOG.md` and the package `version` are updated.
