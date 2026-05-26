from typing import Protocol


class _Ticket(Protocol):
    key: str
    runId: str
    status: str
    url: str


class TicketStore:
    """In-memory ticket index. Production uses Postgres (see schema in acme-docs)."""

    def __init__(self) -> None:
        self._by_key: dict[str, _Ticket] = {}
        self._by_run: dict[str, _Ticket] = {}

    async def save(self, ticket: _Ticket) -> None:
        self._by_key[ticket.key] = ticket
        self._by_run[ticket.runId] = ticket

    async def find_by_key(self, key: str) -> _Ticket | None:
        return self._by_key.get(key)

    async def find_by_run(self, run_id: str) -> _Ticket | None:
        return self._by_run.get(run_id)

    async def update_status(self, key: str, status: str) -> None:
        ticket = self._by_key.get(key)
        if ticket is None:
            return
        # Mutate via setattr to avoid hard-coupling to the Pydantic model.
        setattr(ticket, "status", status)


ticket_store = TicketStore()
