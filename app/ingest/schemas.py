from datetime import UTC, datetime

from pydantic import BaseModel, Field


class PredictionRecordIn(BaseModel):
    output_id: str | None = None
    model_name: str = Field(min_length=1)
    input_payload: dict
    prediction: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    created_at: datetime | None = None


class PredictionIngestRequest(BaseModel):
    records: list[PredictionRecordIn]


class PredictionIngestResponse(BaseModel):
    accepted: int
    rejected: int


class GroundTruthRecordIn(BaseModel):
    output_id: str
    true_label: str = Field(min_length=1)
    adjudicated_at: datetime | None = None


class GroundTruthIngestRequest(BaseModel):
    records: list[GroundTruthRecordIn]


class GroundTruthIngestResponse(BaseModel):
    matched: int
    unmatched: int


def utcnow() -> datetime:
    return datetime.now(UTC)
