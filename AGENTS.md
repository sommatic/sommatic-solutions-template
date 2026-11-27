# Instructions for coding agents

This repository holds Sommatic AI workflows and knowledge resources as JSON files (Git Sync). Each Sommatic AI
installation reads one branch and loads the files through preview and apply. Sommatic AI never writes here: every
change is a pull request.

Read these before changing anything. Every docs page has a Markdown twin: add `.md` to the URL.

- Contract: https://docs.sommatic.ai/en/git-sync.md, then
  [packages](https://docs.sommatic.ai/en/git-sync/packages.md),
  [resource files](https://docs.sommatic.ai/en/git-sync/resource-files.md) and
  [environments and tokens](https://docs.sommatic.ai/en/git-sync/environments-and-tokens.md).
- Full procedure for agents: https://docs.sommatic.ai/en/git-sync/agents.md
- Nodes (config fields, ports, status): https://docs.sommatic.ai/catalog/nodes.json and
  `https://docs.sommatic.ai/en/nodes/<slug>.md`. Use only nodes whose status is `available`.
- Expressions (`{{ $json.field }}`, `$("Node label")`): https://docs.sommatic.ai/en/expressions.md and
  https://docs.sommatic.ai/catalog/expressions.json
- Whole site for an LLM: https://docs.sommatic.ai/llms.txt (index) and https://docs.sommatic.ai/llms-full.txt

The working examples in `support/` and `shared/` show every rule below in a real file.

## Rules

1. **Git is the source of truth.** Change files, never the live resource. Work in a `feature/<short-description>` branch
   created from `development` and open a pull request to `development`. Never push to `development`, `qa` or `main`.
2. **No physical ids and no secrets in resource files.** Use tokens:
   - another resource of this repo → `@@ref.<key>@@`;
   - a value that changes per installation (LLM provider id, credential id, host, organization id, flag) →
     `@@env.NAME@@`, and add `NAME` to `variables` in **every** `environments/*.json`;
   - a secret that must live in a node config → `@@secret.NAME@@`, declared in `secrets` of every environment with
     `{ "from": "live" }` or `{ "from": "credential", "id": "…" }`. Prefer the node's credential selector
     (`connection_id` with `@@env.NAME@@`).
3. **Keep `node_id` stable.** Edit nodes in place; only new nodes get new ids (descriptive, like `node-notify-owner`).
   When you remove a node, also remove its edges and its entry in `editor_state.node_positions`. If you rename a node
   `label`, update every expression that reads it with `$("Label")`.
4. **Edges use declared ports.** `draft_edges[].from.port` must be one of the source node's `ports[].port_id`
   (see the node page). The default port is not always `out` (for example `ai.classify.triage` emits `success`).
5. **A new resource needs an id per installation.** Apply only updates resources that already exist. Ask a person to
   create it in each installation and give you the ids; never invent ids. Then add the file, its entry in the package
   `sommatic.json`, and `"<key>": "<id>"` in `resources` of every environment file.
6. **Validate before the pull request:** `python3 tools/validate.py --fix`, then `python3 tools/validate.py`.
   `--fix` normalizes the format and the `sommatic` header; read every remaining error, it says what to add and where.
   Use `--json` if you need to parse the result.
7. **Describe the pull request:** keys changed, nodes added, removed or changed, and every variable, secret or key that
   someone must add to an environment file.

## Deploying (only when the person you work for asks)

Deploying is a separate permission, and only after the pull request is merged into the branch of that installation:
`POST /platform-infrastructure/git-sync/preview` (writes nothing) → stop if any item has `unresolved` tokens,
`exists: false` or an `error` → `POST /platform-infrastructure/git-sync/apply` with `expected_commit` = the commit the
preview returned. Details: https://docs.sommatic.ai/en/git-sync/preview-and-apply.md

## Stop and ask a person when

- you need a physical id or the value of a secret;
- a preview item has `unresolved` tokens, `exists: false`, or is `unlinked_here`;
- an export left `@@secret.REPLACE_ME@@` and you do not know the secret name or source;
- the only way forward is a direct push, applying a commit that is not the branch head, or deploying to production
  before the merge.

Errors and their fixes: [docs/troubleshooting.md](docs/troubleshooting.md).
