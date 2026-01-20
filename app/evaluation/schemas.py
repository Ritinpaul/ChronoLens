from datetime import datetime

from pydantic import BaseModel, Field


class EvaluationRunRequest(BaseModel):
    model_name: str = Field(min_length=1)
    start_time: datetime | None = None
    end_time: datetime | None = None


class EvaluationRunResponse(BaseModel):
    total_labeled_samples: int
    accuracy: float
    precision: float
    recall: float
    f1: float
    calibration_error: float
    judge_agreement_rate: float
    decision_quality_score: float
