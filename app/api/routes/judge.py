from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.judge.schemas import (
    JudgeRunRequest,
    JudgeRunResponse,
    JudgeValidationRequest,
    JudgeValidationResponse,
)
from app.judge.service import run_judge, validate_judge

router = APIRouter(prefix="/judge", tags=["judge"])


@router.post("/run", response_model=JudgeRunResponse)
def judge_run(payload: JudgeRunRequest, db: Session = Depends(get_db)) -> JudgeRunResponse:
    try:
        result = run_judge(
            db=db,
            model_name=payload.model_name,
            sample_strategy=payload.sample_strategy,
            volume=payload.volume,
            start_time=payload.start_time,
            end_time=payload.end_time,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return JudgeRunResponse(**result)


@router.post("/validate", response_model=JudgeValidationResponse)
def judge_validate(payload: JudgeValidationRequest) -> JudgeValidationResponse:
    try:
        result = validate_judge(payload.gold_dataset_path)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return JudgeValidationResponse(**result)
