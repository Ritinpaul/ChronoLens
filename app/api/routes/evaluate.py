from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.evaluation.schemas import EvaluationRunRequest, EvaluationRunResponse
from app.evaluation.service import run_evaluation

router = APIRouter(prefix="/evaluate", tags=["evaluate"])


@router.post("/run", response_model=EvaluationRunResponse)
def evaluate_run(
    payload: EvaluationRunRequest, db: Session = Depends(get_db)
) -> EvaluationRunResponse:
    try:
        result = run_evaluation(
            db=db,
            model_name=payload.model_name,
            start_time=payload.start_time,
            end_time=payload.end_time,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return EvaluationRunResponse(**result)
