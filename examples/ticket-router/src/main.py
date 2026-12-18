"""Application entry point: wires settings, model, repository and routes."""
from fastapi import FastAPI

from src.config import load_settings
from src.classifier.model import TicketClassifier
from src.db.repo import TicketRepo
from src.core.service import TicketService
from src.api import routes

settings = load_settings()
app = FastAPI(title="ticket-router")


@app.on_event("startup")
def startup() -> None:
    classifier = TicketClassifier(settings.model_path)
    repo = TicketRepo(settings.database_url)
    routes.service = TicketService(classifier, repo, settings)


app.include_router(routes.router)
