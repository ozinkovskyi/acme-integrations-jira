import os
from typing import Literal

import httpx


class AcmeClient:
    def __init__(self) -> None:
        base_url = os.getenv("ACME_BASE_URL", "https://api.acmeworkflow.example/v1")
        token = os.getenv("ACME_API_KEY", "dev-only-api-key")
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10.0,
        )

    async def resume_run(self, run_id: str, decision: Literal["approved", "rejected"], reason: str) -> None:
        resp = await self._client.post(
            f"/runs/{run_id}/resume",
            json={"decision": decision, "reason": reason},
        )
        resp.raise_for_status()

    async def append_run_comment(self, run_id: str, body: str, author: str) -> None:
        resp = await self._client.post(
            f"/runs/{run_id}/comments",
            json={"body": body, "author": author},
        )
        resp.raise_for_status()


acme_client = AcmeClient()
