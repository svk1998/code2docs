from src.core.service import TicketService
from src.classifier.model import Prediction


class FakeClassifier:
    def __init__(self, team, conf):
        self.p = Prediction(team, conf)

    def predict(self, text):
        return self.p


class FakeRepo:
    def insert(self, *a):
        return 1


class S:
    confidence_threshold = 0.5
    fallback_team = "general"


def test_low_confidence_falls_back():
    svc = TicketService(FakeClassifier("billing", 0.2), FakeRepo(), S())
    assert svc.create_ticket("s", "b")["team"] == "general"
