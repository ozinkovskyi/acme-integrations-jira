# acme-integrations-jira

Jira ↔ Acme bidirectional sync. When an Acme workflow's outcome is "needs a human", it opens a Jira ticket in the configured project. When the ticket transitions to Done, the corresponding Acme run resumes.

## Capabilities

- **Outbound** — Acme runs can `pause_for_approval()` which opens a Jira ticket and pauses the run until the ticket transitions to a configured "approved" status
- **Inbound** — Jira webhook listener resumes runs on ticket transitions
- **Comment relay** — comments on the Jira ticket appear in the Acme run timeline and vice versa
- **Field mapping** — workflow custom fields map to Jira custom fields via a YAML config

## Architecture

```
acme-workflows-engine ──► acme-integrations-jira ──► Jira REST API
                                                ◄── Jira webhooks
                                                ──► acme-api-gateway (resume run)
```

## Quickstart

```bash
poetry install
poetry run uvicorn app.main:app --reload --port 3013
```

Required env:
- `JIRA_BASE_URL` (e.g. `https://acmeworkflow.atlassian.net`)
- `JIRA_API_TOKEN`
- `JIRA_USER_EMAIL`
- `JIRA_WEBHOOK_SECRET`
- `ACME_BASE_URL`

## Docs

- [Installation](./docs/installation.md)
- [Field mapping](./docs/field-mapping.md)
- [Runbook](./docs/runbook.md)

Spec: [openapi.yaml](./openapi.yaml)
