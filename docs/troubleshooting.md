# Troubleshooting

Find the message you got, then apply the fix. Most format problems disappear with `python3 tools/validate.py --fix`.

## Validator (`tools/validate.py`)

| Message | Cause | Fix |
| --- | --- | --- |
| `invalid JSON (...)` | A syntax error: trailing comma, missing quote or bracket. | Fix the syntax at the line and column given. |
| `missing field "<field>"` (environment) | The environment file lacks `name`, `branch`, `variables`, `resources` or `secrets`. | `--fix` adds the missing objects; `name` and `branch` you write yourself. |
| `missing "<field>"` (manifest) | `sommatic.json` lacks `name`, `version`, `schema_version` or `resources`. | Add it. See [Packages](https://docs.sommatic.ai/en/git-sync/packages/). |
| `<key> points to a missing file <path>` | The manifest lists a path that does not exist. | Paths are relative to the package folder: `workflows/<name>.json`, not `<package>/workflows/...`. |
| `sommatic.kind must be "workflow"` / `"knowledge-resource"` | The header is missing or has the wrong kind for the manifest section. | `--fix`. |
| `header key '...' does not match the manifest key '...'` | The file and the manifest name the resource differently. | Use the same key in both. Keys are stable ids: change the side that was edited by mistake. |
| `runtime field "<field>" must not be stored` | The file came from a raw API response instead of **Export for Git**. | `--fix` removes it. |
| `@@env.NAME@@ is not declared in environments/<env>.json` | A token has no value in that installation. | Add `"NAME": "<value>"` to `variables` in **every** environment file. |
| `@@ref.<key>@@ is not declared ...` | The resource points to a key that has no id in that installation. | Add the key to `resources` in every environment file, or fix a typo in the key. |
| `@@secret.NAME@@ is not declared ...` | A secret token has no source. | Add `"NAME": { "from": "live" }` or `{ "from": "credential", "id": "…" }` to `secrets`. |
| `@@secret.REPLACE_ME@@ left by an export` | **Export for Git** found a secret it could not name. | Rename the token (`@@secret.PARTNER_KEY@@`) and declare it in `secrets`. |
| `no id for <key>` | An environment file does not map a key to its resource. | Create the resource in that installation and add `"<key>": "<id>"` to `resources`. |
| `duplicated key <key>` | Two files use the same key. | Keys are unique across the repository; rename the newer one. |
| `possible plain-text secret (...)` | A token, password, key or connection string with credentials is written in a file. | Remove it, rotate it if it was ever pushed, store it as a [credential](https://docs.sommatic.ai/en/security/credentials/) and reference it with a token. |
| warning `placeholder value(s)` | An environment file still has the template ids (`…-xxxxxxxxxxxxxxx`). | Replace them before the first apply; the validator does not fail on warnings. |

## Preview

| Result | Cause | Fix |
| --- | --- | --- |
| item with `unresolved: [...]` | Tokens that the environment file of this installation does not declare. | Declare them (see above) and merge. Apply refuses to write the item until the list is empty. |
| item with `exists: false` | The id in `resources` does not exist in this installation. | Create the resource there, or fix the id. |
| item with `error: File key ... does not match manifest key ...` | Header and manifest keys differ. | Same fix as the validator message. |
| `unlinked.reason: not-declared` | The resource id is not in `resources` of the environment file. | Add `"<key>": "<id>"`. |
| `unlinked.reason: no-package` | The environment file declares the key, but no `sommatic.json` lists it. | Add the manifest entry. |
| `unlinked.reason: unlinked-here` / `unlinked_here: true` | Someone stopped syncing the resource in this installation. | Relink it (`/git-sync/link` with `"linked": true`) when the local fix is in Git. |
| Changes you did not expect (nodes removed and added) | A `node_id` changed. | Keep the original `node_id` of every edited node. |

Reference: [Preview and apply](https://docs.sommatic.ai/en/git-sync/preview-and-apply/) and
[Export and unlink](https://docs.sommatic.ai/en/git-sync/export-and-unlink/).

## Apply

| Message | Cause | Fix |
| --- | --- | --- |
| `Please provide expected_commit (the commit you reviewed with preview)` | Apply always needs the reviewed commit. | Run preview and pass its `commit`. |
| `Branch <branch> is at <sha>, not at expected_commit <sha> ...` | The branch moved after your preview. | Preview again and review the new commit. Old commits cannot be applied: roll back with a revert pull request. |
| item `failed`, reason `Unresolved tokens: ...` | Same as `unresolved` in preview. | Declare the tokens and merge. |
| item `failed`, reason `The resource does not exist in this installation` | Same as `exists: false`. | Create it or fix the id. |
| item `skipped`, reason `Unlinked from Git in this installation` | The resource is unlinked here. | Relink it. |
| `success: true` but `failed` > 0 | Apply reports per item. | Read `result.items[].reason` before you call the deploy done. |
| Applied, but runs still use the old workflow | The orchestrator caches workflow definitions. | Wait for the cache to refresh. In test mode, webhooks run the draft; publish for production mode. |

Still stuck? Read the [Guide for coding agents](https://docs.sommatic.ai/en/git-sync/agents/) or the
[Git Sync API reference](https://docs.sommatic.ai/en/api/reference/git-sync/).
