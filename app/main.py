from fastapi import FastAPI

from .routes import tickets, webhook, health

app = FastAPI(
    title="acme-integrations-jira",
    version="0.5.2",
    description="Jira ↔ Acme bidirectional sync",
)

app.include_router(tickets.router, prefix="/v1")
app.include_router(webhook.router)
app.include_router(health.router)
