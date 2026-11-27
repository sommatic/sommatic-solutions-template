# Getting started

From "Use this template" to the first workflow applied in a Sommatic AI installation. Each step links to the docs page
with the details.

## 1. Create your repository

1. On GitHub, click **Use this template** → **Create a new repository**. A private repository is a good default: it
   will hold the ids of your installations.
2. Clone it and run the setup once (needs the [GitHub CLI](https://cli.github.com) with admin rights on the repo):

   ```bash
   tools/setup-repo.sh            # add --approvals 1 to require a review; --dry-run to preview
   ```

   It creates the `development` and `qa` branches (a template only copies `main`) and the ruleset
   `protected-branches`: pull requests only, checks `validate` and `branch-policy` required, no force-push or deletion.
   See [Branches and CI](https://docs.sommatic.ai/en/git-sync/ci/).

3. Decide which branch each installation reads. The template assumes dev reads `development` and prod reads `main`;
   change `branch` in `environments/*.json` if yours differ. Add one file per extra installation (for example
   `environments/qa.json`).

## 2. Keep or replace the examples

`support/` and `shared/` are working examples. To start from them, keep them and continue. To start empty, delete both
folders and their keys from `resources` in every environment file, then copy `templates/package/` to a new folder (for
example `billing/`) and rename the keys (`billing.<resource>`).

## 3. Create the resources in each installation

Apply only updates resources that already exist, so every workflow and knowledge resource must exist once in each
installation before its first sync.

- **New resource:** create it in the Sommatic AI studio (an empty workflow with the same name is enough; the first apply
  fills it).
- **Existing resource:** use it as is. To bring its current content into the repository, open it and use
  **… → Export for Git…**, then save the file it gives you. See
  [Export and unlink](https://docs.sommatic.ai/en/git-sync/export-and-unlink/).

Write down the id of each resource in each installation.

## 4. Fill the environment files

For each installation, edit `environments/<name>.json`:

| Field | What to put |
| --- | --- |
| `resources` | `"<key>": "<id of that resource in this installation>"` for every key of every package. |
| `variables` | The values your files use as `@@env.NAME@@`: LLM provider id, credential ids, hosts, organization id. |
| `secrets` | Where each `@@secret.NAME@@` comes from: `{ "from": "live" }` keeps the value already in the installation, `{ "from": "credential", "id": "…" }` reads a credential. Never the value. |

Then run the validator until it shows no error and no placeholder warning:

```bash
python3 tools/validate.py --fix
python3 tools/validate.py
```

Details: [Environments and tokens](https://docs.sommatic.ai/en/git-sync/environments-and-tokens/).

## 5. Connect the repository in Sommatic AI

In each installation:

1. Create a **read-only token** for the repository. On GitHub, a fine-grained personal access token or a GitHub App
   with **Contents: Read** on this repository is enough.
2. Store it as a credential: *Platform infrastructure → Credentials*, type **API Key**. See
   [Credentials](https://docs.sommatic.ai/en/security/credentials/).
3. Create a connection in *Platform infrastructure → Git repositories*.

   | Field | Value |
   | --- | --- |
   | Provider | GitHub (set the base URL only for GitHub Enterprise Server) |
   | Repository | `owner/name` |
   | Branch | The branch this installation reads (`development` for dev, `main` for prod) |
   | Environment | The environment file name without `.json` (`dev`, `prod`) |
   | Credential | The credential from step 2 |
   | Root path | Empty, unless the packages live in a subfolder |

4. Use **Test**. It checks the credential, the branch and the environment file, and lists the packages.

## 6. Preview and apply

1. Merge your pull request into the branch of the installation (start with `development`).
2. Open the connection → **Packages**. Each resource shows *Up to date*, *Changes in Git*, *Not mapped* or *Error*.
3. **Sync package** shows the preview first: the commit, and for each resource the nodes, edges and fields that change.
   Nothing is written until you confirm.
4. Confirm to apply that exact commit. **Publish a new version after applying** is checked by default; clear it to
   only write the draft.

With the API, or from an agent:
[Preview and apply](https://docs.sommatic.ai/en/git-sync/preview-and-apply/).

> Apply writes the workflow **draft**. Webhooks called in test mode run the draft, so in an installation that serves
> traffic in test mode, applying is already deploying.

## 7. Promote

Open a pull request from `development` to `qa`, then from `qa` to `main`. After each merge, preview and apply in the
installation that reads that branch. Rollbacks are a revert pull request, then a new apply.

Something failed? See [Troubleshooting](troubleshooting.md).
