from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.ingest.schemas import (
    GroundTruthIngestRequest,
    GroundTruthIngestResponse,
    PredictionIngestRequest,
    PredictionIngestResponse,
)
from app.ingest.service import ingest_ground_truth, ingest_predictions

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/predictions", response_model=PredictionIngestResponse)
def ingest_predictions_endpoint(
    payload: PredictionIngestRequest,
    db: Session = Depends(get_db),
) -> PredictionIngestResponse:
    accepted, rejected = ingest_predictions(db, payload.records)
    return PredictionIngestResponse(accepted=accepted, rejected=rejected)


@router.post("/ground-truth", response_model=GroundTruthIngestResponse)
def ingest_ground_truth_endpoint(
    payload: GroundTruthIngestRequest,
    db: Session = Depends(get_db),
) -> GroundTruthIngestResponse:
    matched, unmatched = ingest_ground_truth(db, payload.records)
    return GroundTruthIngestResponse(matched=matched, unmatched=unmatched)
