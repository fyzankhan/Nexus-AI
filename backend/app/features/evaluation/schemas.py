from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EvaluationItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    question: str
    reference_answer: str
    expected_sources: list[str]
    active: bool


class EvaluationResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    item_id: str
    response: str | None
    citations: list[dict[str, object]]
    groundedness_score: float | None
    relevance_score: float | None
    answer_quality_score: float | None
    retrieval_score: float | None
    citation_accuracy: float | None
    retrieval_hit: bool
    error: str | None


class EvaluationRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    item_count: int
    groundedness_score: float | None
    relevance_score: float | None
    answer_quality_score: float | None
    retrieval_score: float | None
    citation_accuracy: float | None
    error: str | None
    created_at: datetime
    completed_at: datetime | None
    results: list[EvaluationResultRead] = []

