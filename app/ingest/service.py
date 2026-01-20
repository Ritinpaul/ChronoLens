from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import GroundTruth, ModelOutput
from app.ingest.schemas import GroundTruthRecordIn, PredictionRecordIn


def _ts_or_now(ts: datetime | None) -> datetime:
    return ts or datetime.now(UTC)


def ingest_predictions(db: Session, records: list[PredictionRecordIn]) -> tuple[int, int]:
    accepted = 0
    rejected = 0
    seen_ids: set[str] = set()

    for record in records:
        output_id = record.output_id or uuid4().hex
        if output_id in seen_ids:
            rejected += 1
            continue

        existing = db.scalar(select(ModelOutput).where(ModelOutput.output_id == output_id))
        if existing:
            rejected += 1
            continue

        db.add(
            ModelOutput(
                output_id=output_id,
                model_name=record.model_name,
                input_payload=record.input_payload,
                prediction=record.prediction,
                confidence=record.confidence,
                created_at=_ts_or_now(record.created_at),
            )
        )
        seen_ids.add(output_id)
        accepted += 1

    db.commit()
    return accepted, rejected


def ingest_ground_truth(db: Session, records: list[GroundTruthRecordIn]) -> tuple[int, int]:
    matched = 0
    unmatched = 0

    for record in records:
        output = db.scalar(select(ModelOutput).where(ModelOutput.output_id == record.output_id))
        if not output:
            unmatched += 1
            continue

        existing = db.scalar(select(GroundTruth).where(GroundTruth.output_id == record.output_id))
        if existing:
            existing.true_label = record.true_label
            existing.adjudicated_at = _ts_or_now(record.adjudicated_at)
        else:
            db.add(
                GroundTruth(
                    output_id=record.output_id,
                    true_label=record.true_label,
                    adjudicated_at=_ts_or_now(record.adjudicated_at),
                )
            )
        matched += 1

    db.commit()
    return matched, unmatched
