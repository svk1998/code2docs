from dataclasses import dataclass

import torch

from src.classifier.labels import TEAMS


@dataclass
class Prediction:
    team: str
    confidence: float


class TicketClassifier:
    """Wraps the trained routing model. One shared instance; not thread-safe."""

    def __init__(self, model_path: str):
        self.model = torch.jit.load(model_path)
        self.model.eval()

    def _clean(self, text: str) -> str:
        return " ".join(text.lower().split())[:2000]

    def predict(self, text: str) -> Prediction:
        with torch.no_grad():
            probs = self.model(self._clean(text)).softmax(-1)
        conf, idx = probs.max(-1)
        return Prediction(team=TEAMS[int(idx)], confidence=float(conf))
