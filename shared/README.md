# shared (example package)

Building blocks that other packages call. A package can reference a resource of another package with
`@@ref.<key>@@`: `support.intake` calls `shared.notify`, and `shared.notify` only accepts calls from `support.intake`.

| Key | File | What it is |
| --- | --- | --- |
| `shared.notify` | `workflows/notify.json` | Sub-workflow: formats a message and posts it to the team channel webhook |

## Flow of `shared.notify`

```text
From caller ──out──▶ Compose message ──out──▶ Post to channel
(workflow.trigger)    (data.template)          (io.http)
```

It receives `{ category, subcategory, subject, email }` from the caller.

## Tokens it uses

| Where | Token | Declared in `environments/*.json` |
| --- | --- | --- |
| Allowed caller | `@@ref.support.intake@@` | `resources` |
| Channel webhook URL | `@@env.NOTIFY_WEBHOOK_URL@@` | `variables` |
| Credential of the HTTP call | `@@env.NOTIFY_CREDENTIAL_ID@@` | `variables` (the id only; the secret stays in Sommatic AI) |
| Organization of the workflow | `@@env.ORGANIZATION_ID@@` | `variables` |

## Node docs

- [workflow.trigger](https://docs.sommatic.ai/en/nodes/workflow.trigger/)
- [data.template](https://docs.sommatic.ai/en/nodes/data.template/): Handlebars, so `{{category}}` reads the payload
  directly and is not an expression
- [io.http](https://docs.sommatic.ai/en/nodes/io.http/)
- [Credentials](https://docs.sommatic.ai/en/security/credentials/)
