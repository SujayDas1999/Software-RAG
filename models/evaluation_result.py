from pydantic import BaseModel


class EvaluationResult(BaseModel):
    score: float
    reason: str