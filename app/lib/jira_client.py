import base64
import os
from typing import Any

import httpx


class JiraClient:
    """Thin Jira REST v3 wrapper. Auth uses email + API token (Basic)."""

    def __init__(self) -> None:
        self.base_url = os.getenv("JIRA_BASE_URL", "https://acmeworkflow.atlassian.net")
        email = os.getenv("JIRA_USER_EMAIL", "")
        token = os.getenv("JIRA_API_TOKEN", "")
        creds = base64.b64encode(f"{email}:{token}".encode()).decode()
        self._headers = {
            "Authorization": f"Basic {creds}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        self._client = httpx.AsyncClient(base_url=f"{self.base_url}/rest/api/3", timeout=10.0)

    async def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        assignee: str | None,
        custom_fields: dict[str, Any],
    ) -> dict[str, Any]:
        fields: dict[str, Any] = {
            "project": {"key": project_key},
            "summary": summary,
            "description": _adf(description),
            "issuetype": {"name": "Task"},
            **custom_fields,
        }
        if assignee:
            fields["assignee"] = {"accountId": assignee}
        resp = await self._client.post("/issue", headers=self._headers, json={"fields": fields})
        resp.raise_for_status()
        return resp.json()

    async def add_comment(self, issue_key: str, body: str) -> None:
        resp = await self._client.post(
            f"/issue/{issue_key}/comment",
            headers=self._headers,
            json={"body": _adf(body)},
        )
        resp.raise_for_status()


def _adf(text: str) -> dict[str, Any]:
    """Atlassian Document Format wrapper — Jira Cloud requires ADF, not plain markdown."""
    return {
        "type": "doc",
        "version": 1,
        "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": text}]},
        ],
    }


jira_client = JiraClient()
