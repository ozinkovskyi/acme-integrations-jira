# Runbook

## Stuck runs (not resuming after Jira transition)

**Symptom**: Acme run shows `paused` even after the Jira ticket is marked Done.

**Causes (most-likely first)**:
1. **Status name mismatch** — `APPROVED_STATUSES` in `app/routes/webhook.py` only matches the exact names there. If your project uses "Closed" instead of "Done", add it.
2. **Webhook never arrived** — check the Jira webhook config. The events tab in Jira admin shows recent deliveries with HTTP status.
3. **Signature mismatch** — our service returns 401. Common cause: webhook secret in Jira admin doesn't match `JIRA_WEBHOOK_SECRET` env on our side.

**Recovery**:
- Manual resume from the Acme dashboard with reason "Jira webhook lost".
- If many runs stuck: temporarily comment out the signature check, observe one webhook to confirm payload shape, then fix and redeploy.

## Duplicate tickets

**Symptom**: Same run opens two Jira tickets.

**Cause**: Our `POST /v1/tickets` returns 409 on duplicate `runId`, but only because the in-memory store. After a restart, the store is empty and we'll create a duplicate.

**Fix**: Production runs against Postgres (see `acme-docs/internal/data-models.md`). Confirm via `SELECT * FROM jira_tickets WHERE runId = ?` that the record exists.

## Jira rate limit

**Symptom**: HTTP 429 from Jira.

**Response**: Jira Cloud rate-limits aggressively. Our service has no client-side throttle. Mitigations:
1. Reduce the rate of `pause_for_approval()` calls in workflows.
2. Use the `Retry-After` header (we don't currently respect it — known gap, tracked in OPS-2018).

## SLO

- 99% of `POST /v1/tickets` calls complete within 2s
- 99% of webhook → Acme resumes complete within 5s end-to-end
