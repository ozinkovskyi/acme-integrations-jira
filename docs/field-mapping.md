# Field mapping

## How it works

When Acme calls `POST /v1/tickets` with arbitrary fields in the `fields` object, this service translates them through [field-mapping.yaml](../field-mapping.yaml) before forwarding to Jira.

Acme passes human-readable keys (e.g. `priority`). Jira expects custom-field ids (e.g. `customfield_10031`). The mapping resolves one to the other.

## Format

```yaml
acme_field_name: jira_customfield_id
```

Unmapped keys are silently dropped. (We considered erroring out — chose drop because field schemas evolve and a misnamed key shouldn't fail an entire ticket creation. Operators see the dropped fields in our debug logs.)

## Finding Jira custom-field ids

Two ways:

**Via UI**: Jira admin → Issues → Custom fields → click the field → the URL contains `customFieldId=XXXXX`.

**Via API**: `GET /rest/api/3/field` returns a list of all fields with their ids. The `id` field of each entry is what you want.

## Common pitfall

If the Jira project uses a "screens" config that hides a custom field from the create-issue screen, our `POST /issue` call will succeed but the field value won't appear. Fix: add the field to the create screen in Jira admin.

## Reserved field ids we don't allow mapping

These are set by us directly, not via mapping:
- `summary`
- `description`
- `assignee`
- `issuetype`

If you put these in the Acme `fields` object they'll be ignored (and won't override the top-level values in the request).

## Two-way assignee sync (planned)

When the Jira ticket assignee changes, mirror that to the Acme run owner. Currently one-way (Acme → Jira via the optional `assignee` field). Tracked in OPS-2041.
