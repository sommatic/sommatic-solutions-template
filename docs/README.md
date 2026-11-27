# Documentation map

This repository does not copy the Sommatic AI documentation. It links to the exact page for each task, so what you
read is always current. Every page is available in English (`/en/`), Spanish (`/es/`) and Chinese (`/zh/`), and has a
Markdown twin for agents: add `.md` to the URL (for example `https://docs.sommatic.ai/en/git-sync.md`).

What is specific to this repository lives here:

- [Getting started](getting-started.md): from "Use this template" to the first apply.
- [Troubleshooting](troubleshooting.md): every validator, preview and apply error, its cause and its fix.

## By task

| Task | Read |
| --- | --- |
| Understand Git Sync | [Overview](https://docs.sommatic.ai/en/git-sync/) |
| Write a manifest | [Packages](https://docs.sommatic.ai/en/git-sync/packages/) |
| Write a workflow or knowledge file | [Resource files](https://docs.sommatic.ai/en/git-sync/resource-files/) |
| Values per installation, ids and secrets | [Environments and tokens](https://docs.sommatic.ai/en/git-sync/environments-and-tokens/) |
| Deploy a commit | [Preview and apply](https://docs.sommatic.ai/en/git-sync/preview-and-apply/) |
| Bring a studio change to Git, or stop syncing a resource | [Export and unlink](https://docs.sommatic.ai/en/git-sync/export-and-unlink/) |
| Branches and CI checks | [Branches and CI](https://docs.sommatic.ai/en/git-sync/ci/) |
| Let a coding agent do it | [Guide for coding agents](https://docs.sommatic.ai/en/git-sync/agents/) |
| Ports, envelopes and how nodes connect | [Ports and envelope](https://docs.sommatic.ai/en/workflows/ports-and-envelope/) |
| Call one workflow from another | [Sub-workflows](https://docs.sommatic.ai/en/workflows/sub-workflows/) |
| Start a workflow | [Triggers](https://docs.sommatic.ai/en/workflows/triggers/) and [Webhooks](https://docs.sommatic.ai/en/workflows/webhooks/) |
| Handle failures | [Errors](https://docs.sommatic.ai/en/workflows/errors/) and [Gotchas](https://docs.sommatic.ai/en/workflows/gotchas/) |
| Limits | [Limits](https://docs.sommatic.ai/en/workflows/limits/) |
| Choose and configure a node | [Node catalog](https://docs.sommatic.ai/en/nodes/), one page per node at `/en/nodes/<slug>/` |
| Use data from earlier nodes | [Expressions](https://docs.sommatic.ai/en/expressions/) |
| Knowledge resources (taxonomies, references) | [Knowledge resources](https://docs.sommatic.ai/en/ai/knowledge-resources/) |
| Store secrets | [Credentials](https://docs.sommatic.ai/en/security/credentials/) |
| Call the API | [Authentication](https://docs.sommatic.ai/en/api/authentication/) and [Git Sync API reference](https://docs.sommatic.ai/en/api/reference/git-sync/) |
| Agents, MCP, CLI and skills | [Build with agents](https://docs.sommatic.ai/en/agents/) |

## Machine-readable entry points

| Resource | URL |
| --- | --- |
| Site index for LLMs | https://docs.sommatic.ai/llms.txt (per language: `/en/llms.txt`, `/es/llms.txt`, `/zh/llms.txt`) |
| Whole site in one file | https://docs.sommatic.ai/llms-full.txt |
| Node catalog (slug, status, config, ports) | https://docs.sommatic.ai/catalog/nodes.json |
| Expression catalog | https://docs.sommatic.ai/catalog/expressions.json |
| OpenAPI | https://docs.sommatic.ai/openapi/sommatic.json |
| Package schema | https://docs.sommatic.ai/schemas/git-sync/package.schema.json |
| Environment schema | https://docs.sommatic.ai/schemas/git-sync/environment.schema.json |
| Resource header schema | https://docs.sommatic.ai/schemas/git-sync/resource-header.schema.json |

## Nodes used by the examples

| Node | Used in | Docs |
| --- | --- | --- |
| `webhook.trigger` | `support.intake` | https://docs.sommatic.ai/en/nodes/webhook.trigger/ |
| `ai.classify.triage` | `support.intake` | https://docs.sommatic.ai/en/nodes/ai.classify.triage/ |
| `flow.if` | `support.intake` | https://docs.sommatic.ai/en/nodes/flow.if/ |
| `human.task.create` | `support.intake` | https://docs.sommatic.ai/en/nodes/human.task.create/ |
| `workflow.chain` | `support.intake` | https://docs.sommatic.ai/en/nodes/workflow.chain/ |
| `workflow.trigger` | `shared.notify` | https://docs.sommatic.ai/en/nodes/workflow.trigger/ |
| `data.template` | `shared.notify` | https://docs.sommatic.ai/en/nodes/data.template/ |
| `io.http` | `shared.notify` | https://docs.sommatic.ai/en/nodes/io.http/ |
