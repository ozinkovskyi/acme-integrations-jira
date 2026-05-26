from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..lib.jira_client import jira_client
from ..lib.ticket_store import ticket_store
from ..lib.field_mapping import apply_mapping

router = APIRouter(tags=["tickets"])


class OpenTicketRequest(BaseModel):
    runId: str = Field(..., description="Acme run id (the paused run that needs approval)")
    summary: str
    description: str | None = None
    projectKey: str | None = None
    assignee: str | None = None
    fields: dict[str, object] = Field(default_factory=dict)


class Ticket(BaseModel):
    key: str
    runId: str
    status: str
    url: str


@router.post("/tickets", status_code=201, response_model=Ticket)
async def open_ticket(req: OpenTicketRequest) -> Ticket:
    existing = await ticket_store.find_by_run(req.runId)
    if existing:
        raise HTTPException(status_code=409, detail=f"Ticket {existing.key} already open for run {req.runId}")

    jira_fields = apply_mapping(req.fields)
    issue = await jira_client.create_issue(
        project_key=req.projectKey or "OPS",
        summary=req.summary,
        description=req.description or "",
        assignee=req.assignee,
        custom_fields=jira_fields,
    )

    ticket = Ticket(
        key=issue["key"],
        runId=req.runId,
        status=issue["fields"]["status"]["name"],
        url=f"{jira_client.base_url}/browse/{issue['key']}",
    )
    await ticket_store.save(ticket)
    return ticket


class CommentRequest(BaseModel):
    body: str
    author: str | None = None


@router.post("/tickets/{ticket_key}/comment", status_code=204)
async def comment_on_ticket(ticket_key: str, req: CommentRequest) -> None:
    body = req.body
    if req.author:
        body = f"_From {req.author} in Acme:_\n\n{body}"
    await jira_client.add_comment(ticket_key, body)
