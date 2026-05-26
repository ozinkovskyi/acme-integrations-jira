import hashlib
import hmac
import os

from fastapi import APIRouter, Header, HTTPException, Request

from ..lib.acme_client import acme_client
from ..lib.ticket_store import ticket_store

router = APIRouter(tags=["webhook"])

# Status names that resume the paused Acme run.
APPROVED_STATUSES = {"Done", "Approved", "Resolved"}
REJECTED_STATUSES = {"Won't Do", "Rejected", "Cancelled"}

WEBHOOK_SECRET = os.getenv("JIRA_WEBHOOK_SECRET", "dev-only-secret")


@router.post("/webhook")
async def receive_webhook(
    request: Request,
    x_atlassian_webhook_identifier: str | None = Header(None),
    x_hub_signature: str | None = Header(None),
) -> dict[str, str]:
    body = await request.body()
    if not _verify_signature(body, x_hub_signature):
        raise HTTPException(status_code=401, detail="invalid signature")

    payload = await request.json()
    event = payload.get("webhookEvent")

    if event == "jira:issue_updated":
        await _on_issue_updated(payload)
    elif event == "comment_created":
        await _on_comment_created(payload)
    # Other events ignored — we only subscribe to two.

    return {"status": "ok"}


def _verify_signature(body: bytes, header_signature: str | None) -> bool:
    if not header_signature:
        return False
    expected = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", header_signature)


async def _on_issue_updated(payload: dict[str, object]) -> None:
    issue = payload.get("issue") or {}
    if not isinstance(issue, dict):
        return
    key = issue.get("key")
    if not isinstance(key, str):
        return

    ticket = await ticket_store.find_by_key(key)
    if not ticket:
        # Not one of ours — ignore.
        return

    fields = issue.get("fields") or {}
    if not isinstance(fields, dict):
        return
    status_obj = fields.get("status") or {}
    if not isinstance(status_obj, dict):
        return
    new_status = status_obj.get("name")
    if not isinstance(new_status, str):
        return

    if new_status in APPROVED_STATUSES:
        await acme_client.resume_run(ticket.runId, decision="approved", reason=f"Jira {key} -> {new_status}")
    elif new_status in REJECTED_STATUSES:
        await acme_client.resume_run(ticket.runId, decision="rejected", reason=f"Jira {key} -> {new_status}")
    # Other transitions: just store the new status for visibility.
    await ticket_store.update_status(key, new_status)


async def _on_comment_created(payload: dict[str, object]) -> None:
    issue = payload.get("issue") or {}
    comment = payload.get("comment") or {}
    if not isinstance(issue, dict) or not isinstance(comment, dict):
        return
    key = issue.get("key")
    body = comment.get("body")
    author_obj = comment.get("author") or {}
    if not isinstance(key, str) or not isinstance(body, str):
        return
    if not isinstance(author_obj, dict):
        return
    author = author_obj.get("displayName")
    if not isinstance(author, str):
        author = "(unknown)"

    ticket = await ticket_store.find_by_key(key)
    if not ticket:
        return

    await acme_client.append_run_comment(ticket.runId, body=body, author=f"jira:{author}")
