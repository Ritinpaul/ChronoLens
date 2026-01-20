from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class JudgeRunRequest(BaseModel):
    model_name: str = Field(min_length=1)
    sample_strategy: Literal["daily_sample", "latest", "all"] = "daily_sample"
    volume: int = Field(default=100, ge=1, le=5000)
    start_time: datetime | None = None
    end_time: datetime | None = None


class JudgeRunResponse(BaseModel):
    processed: int
    stored: int
    agreement_rate: float
    llm_model: str


class JudgeValidationRequest(BaseModel):
    gold_dataset_path: str = "data/sample/judge_gold.jsonl"


class JudgeValidationResponse(BaseModel):
    evaluated_records: int
    best_threshold: float
    agreement_rate: float
    meets_target: bool
