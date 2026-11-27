# sommatic-solutions-template

Start a repository for your [Sommatic AI](https://sommatic.ai) workflows and knowledge resources. With
[Git Sync](https://docs.sommatic.ai/en/git-sync/), the repository is the source of truth: people and coding agents
change JSON files through pull requests, and each Sommatic AI installation previews and applies the branch it reads.

This template gives you a working layout, two example packages, a validator that repairs format problems, CI checks,
branch protection in one command, and instructions for coding agents.

- [Quick start](#quick-start)
- [What is inside](#what-is-inside)
- [How it works](#how-it-works)
- [Making a change](#making-a-change)
- [Working with coding agents](#working-with-coding-agents)
- [Validation](#validation)
- [Branches](#branches)
- [Documentation](#documentation)

## Quick start

1. **Use this template** → create your repository (private is a good default).
2. Create the deployment branches and protect them:

   ```bash
   tools/setup-repo.sh
   ```

3. Create each workflow and knowledge resource once in each Sommatic AI installation, and put their ids, provider ids
   and credential ids in `environments/dev.json` and `environments/prod.json`.
4. Check everything resolves:

   ```bash
   python3 tools/validate.py --fix && python3 tools/validate.py
   ```

5. In Sommatic AI, connect the repository (*Platform infrastructure → Git repositories*) and sync a package.

Step by step, with every field explained: [docs/getting-started.md](docs/getting-started.md).

## What is inside

```text
.
├── support/                 # example package: triage of support requests with AI and human review
│   ├── sommatic.json        #   manifest: lists the resources and their keys
│   ├── workflows/intake.json
│   └── knowledge/taxonomy.json
├── shared/                  # example package: a sub-workflow other packages call
│   ├── sommatic.json
│   └── workflows/notify.json
├── environments/
│   ├── dev.json             # branch: development · ids and values of the dev installation
│   └── prod.json            # branch: main · ids and values of the prod installation
├── templates/package/       # skeleton for a new package (ignored by Sommatic AI and the validator)
├── tools/
│   ├── validate.py          # validator, Python 3 standard library only
│   ├── setup-repo.sh        # creates development and qa, and the branch ruleset
│   └── tests/               # tests of the validator
├── docs/                    # getting started, troubleshooting, map of the Sommatic AI docs
├── AGENTS.md                # instructions for coding agents (CLAUDE.md points here)
├── .claude/skills/          # Git Sync skill for Claude Code
├── .github/                 # CI (validate, branch-policy) and pull request template
└── .vscode/settings.json    # JSON Schema autocompletion for manifests, environments and resource files
```

## How it works

| Piece | What it is |
| --- | --- |
| **Package** | Any folder with a `sommatic.json`. It lists its workflows and knowledge resources, each with a stable logical `key` such as `support.intake`. [Packages](https://docs.sommatic.ai/en/git-sync/packages/) |
| **Resource file** | One JSON file per workflow or knowledge resource: the studio export format plus a `sommatic` header. [Resource files](https://docs.sommatic.ai/en/git-sync/resource-files/) |
| **Environment file** | `environments/<name>.json`: the branch an installation reads, the physical id of each key, and the values that change per installation. |
| **Token** | `@@env.NAME@@`, `@@ref.<key>@@` and `@@secret.NAME@@` inside resource files. Sommatic AI replaces them with the environment values when it syncs, so one file serves every installation. [Environments and tokens](https://docs.sommatic.ai/en/git-sync/environments-and-tokens/) |
| **Preview and apply** | Preview shows what would change and writes nothing. Apply writes exactly the commit you previewed, which must still be the head of the branch. [Preview and apply](https://docs.sommatic.ai/en/git-sync/preview-and-apply/) |

Sommatic AI never pushes to this repository. To bring a change made in the studio into Git, use
**… → Export for Git…** and commit the file it gives you.
[Export and unlink](https://docs.sommatic.ai/en/git-sync/export-and-unlink/)

## Making a change

Every change goes in a `feature/<topic>` branch and a pull request to `development`.

**Change an existing workflow or knowledge resource.** Edit the file (keep every `node_id`), or change it in the dev
studio and replace the file with **Export for Git**. Validate, open the pull request, then preview and apply in dev.

**Add a resource to a package.** Create it in each installation first to get its ids. Add the file, its entry in the
package `sommatic.json`, and `"<key>": "<id>"` in `resources` of every environment file.

**Add a package.** Copy `templates/package/` to a new folder, rename the package and its keys, and add the keys to every
environment file.

**Add a variable or a secret.** Add it to `variables` (or `secrets`) of **every** environment file, then use
`@@env.NAME@@` (or `@@secret.NAME@@`) in the resource. Prefer credentials over secrets in node configs.
[Credentials](https://docs.sommatic.ai/en/security/credentials/)

**Remove a resource.** Delete the file, its manifest entry and its ids. Sommatic AI stops syncing it; the installed
resource is not deleted.

## Working with coding agents

[AGENTS.md](AGENTS.md) is the instruction file that Codex, Cursor, Claude Code and other agents read. It sends them to
the Markdown version of the docs, the node catalog (`https://docs.sommatic.ai/catalog/nodes.json`) and the validator, and
says when they must stop and ask a person. Claude Code also loads the `sommatic-git-sync` skill in `.claude/skills/`.

More: [Guide for coding agents](https://docs.sommatic.ai/en/git-sync/agents/) and
[Build with agents](https://docs.sommatic.ai/en/agents/).

## Validation

```bash
python3 tools/validate.py          # check; exit code 1 on errors, warnings do not fail
python3 tools/validate.py --fix    # repair format, sommatic headers and runtime fields, then check
python3 tools/validate.py --json   # report for agents and CI
```

It checks that manifests and resources are valid, keys are unique and match, every token resolves in **every**
environment, every key has an id in every environment, no runtime field is stored, and no secret is written in plain
text. Each error says what to add and where. It runs as the `validate` check of every pull request.
Errors explained: [docs/troubleshooting.md](docs/troubleshooting.md).

## Branches

| Branch | Purpose | Read by |
| --- | --- | --- |
| `feature/<topic>` | Work of a developer or an agent | — |
| `development` | Integration | the dev installation |
| `qa` | Review before production | a qa installation, if you have one |
| `main` | Approved for production | the prod installation |

`tools/setup-repo.sh` protects `development`, `qa` and `main`: pull requests only, `validate` and `branch-policy` must
pass, no force-push or deletion. `branch-policy` enforces the path `feature/*` → `development` → `qa` → `main`, so a
change cannot skip a stage. Rollbacks follow the same path as a revert pull request.
[Branches and CI](https://docs.sommatic.ai/en/git-sync/ci/)

## Documentation

- [docs/getting-started.md](docs/getting-started.md): from this template to the first apply.
- [docs/troubleshooting.md](docs/troubleshooting.md): errors and fixes.
- [docs/README.md](docs/README.md): which page of [docs.sommatic.ai](https://docs.sommatic.ai/en/) to read for each
  task, and the machine-readable entry points (`llms.txt`, node catalog, schemas, OpenAPI).

Documentation is available in [English](https://docs.sommatic.ai/en/git-sync/),
[Spanish](https://docs.sommatic.ai/es/git-sync/) and [Chinese](https://docs.sommatic.ai/zh/git-sync/).

---

<p align="center">
  <a href="https://sommatic.ai"><img src="docs/assets/sommatic-logo-badge.svg" alt="Sommatic AI" height="44"></a>
</p>

<p align="center">
  Built on <a href="https://sommatic.ai"><b>Sommatic AI</b></a>
  &nbsp;·&nbsp; <a href="https://docs.sommatic.ai/en/">Documentation</a>
  &nbsp;·&nbsp; <a href="https://github.com/sommatic">github.com/sommatic</a>
</p>
