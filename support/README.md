# support (example package)

Triage of inbound support requests. Keep it as a starting point or delete the folder and its keys from
`environments/*.json`.

| Key | File | What it is |
| --- | --- | --- |
| `support.intake` | `workflows/intake.json` | Workflow: webhook → classify → review if uncertain → notify |
| `support.taxonomy` | `knowledge/taxonomy.json` | Knowledge resource: the categories the classifier chooses from |

## Flow of `support.intake`

```text
Support webhook ──out──▶ Classify request ──success──▶ Needs review? ──false──▶ Notify team
 (webhook.trigger)        (ai.classify.triage)          (flow.if)       │         (workflow.chain → shared.notify)
                                                                        └─true──▶ Review classification ──created──▶ Notify team
                                                                                   (human.task.create)
```

The webhook expects a JSON body `{ "email", "subject", "message" }` and the header `x-webhook-token`.

## Tokens it uses

| Where | Token | Declared in `environments/*.json` |
| --- | --- | --- |
| Webhook header secret | `@@secret.SUPPORT_WEBHOOK_TOKEN@@` | `secrets` (dev keeps the live value, prod reads a credential) |
| Taxonomy of the classifier | `@@ref.support.taxonomy@@` | `resources` |
| LLM provider of the classifier | `@@env.LLM_PROVIDER_ID@@` | `variables` |
| Organization of the workflow, the knowledge resource and the task | `@@env.ORGANIZATION_ID@@` | `variables` |
| Reviewer of the task | `@@env.SUPPORT_REVIEWER@@` | `variables` |
| Sub-workflow called to notify | `@@ref.shared.notify@@` | `resources` (key of another package) |

## Node docs

- [webhook.trigger](https://docs.sommatic.ai/en/nodes/webhook.trigger/)
- [ai.classify.triage](https://docs.sommatic.ai/en/nodes/ai.classify.triage/): its default port is `success`, not `out`
- [flow.if](https://docs.sommatic.ai/en/nodes/flow.if/)
- [human.task.create](https://docs.sommatic.ai/en/nodes/human.task.create/)
- [workflow.chain](https://docs.sommatic.ai/en/nodes/workflow.chain/) and [Sub-workflows](https://docs.sommatic.ai/en/workflows/sub-workflows/)
- [Knowledge resources](https://docs.sommatic.ai/en/ai/knowledge-resources/)
