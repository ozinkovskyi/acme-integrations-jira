# Installation

## 1. Provision the Jira service account

Use a dedicated Jira account (NOT a real person's). Reasoning: comments and transitions on tickets appear under whichever account performs them — using a personal account leaks ownership info and breaks audit trails when the person leaves.

1. In Jira admin → Users → Invite a user (e.g. `acme-bot@yourcompany.com`).
2. Add the service account to the `developers` project role on the project(s) that will receive tickets.
3. Generate an API token at https://id.atlassian.com/manage-profile/security/api-tokens (logged in as the service account).
4. Set env vars:
   - `JIRA_USER_EMAIL=acme-bot@yourcompany.com`
   - `JIRA_API_TOKEN=<the-token>`

## 2. Configure the inbound webhook

In Jira admin → System → Webhooks:

- URL: `https://jira.acmeworkflow.example/webhook`
- Events: `jira:issue_updated`, `comment_created`
- JQL filter: `project = OPS` (restrict to project(s) where Acme creates tickets — reduces noise + scope of secret)
- Secret: matches `JIRA_WEBHOOK_SECRET` env on our side. Both sides HMAC the body.

The `X-Hub-Signature` header on each delivery is `sha256=<hex>`. We verify in [webhook.py](../app/routes/webhook.py).

## 3. Configure the project

In your Jira project, create custom fields for any Acme workflow inputs you want to surface. Then edit [field-mapping.yaml](../field-mapping.yaml) to map Acme field names → Jira custom-field ids. Restart the service to load the new mapping.

## 4. Test the round-trip

From the Acme dashboard, run a workflow that calls `pause_for_approval()`. A Jira ticket should appear in the configured project within ~3 seconds. Transition it to Done — the Acme run should resume within ~5 seconds (Jira webhook latency + our processing).
