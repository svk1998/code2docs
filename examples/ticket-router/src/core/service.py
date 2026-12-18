from src.classifier.model import TicketClassifier, Prediction
from src.db.repo import TicketRepo
from src.config import Settings


class TicketService:
    def __init__(self, classifier: TicketClassifier, repo: TicketRepo, settings: Settings):
        self.classifier = classifier
        self.repo = repo
        self.settings = settings

    def create_ticket(self, subject: str, body: str) -> dict:
        pred: Prediction = self.classifier.predict(f"{subject}\n{body}")
        team = pred.team
        if pred.confidence < self.settings.confidence_threshold:
            team = self.settings.fallback_team
        ticket_id = self.repo.insert(subject, body, team, pred.confidence)
        return {"id": ticket_id, "team": team, "confidence": pred.confidence}

    def get(self, ticket_id: int) -> dict | None:
        return self.repo.get(ticket_id)

    def reassign(self, ticket_id: int, team: str) -> dict:
        self.repo.update_team(ticket_id, team)
        return {"id": ticket_id, "team": team}

    def close(self, ticket_id: int) -> bool:
        return self.repo.close(ticket_id) > 0
