from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.db.models import EvalMetric, GroundTruth, JudgeScore, ModelOutput
from app.evaluation.metrics import (
    compute_accuracy,
    compute_calibration_error,
    compute_decision_quality_score,
    compute_macro_precision_recall_f1,
)


def _build_time_filters(start_time: datetime | None, end_time: datetime | None):
    filters = []
    if start_time is not None:
        filters.append(ModelOutput.created_at >= start_time)
    if end_time is not None:
        filters.append(ModelOutput.created_at <= end_time)
    return filters


def run_evaluation(
    db: Session,
    model_name: str,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
) -> dict[str, float | int]:
    time_filters = _build_time_filters(start_time, end_time)
    base_filters = [ModelOutput.model_name == model_name, *time_filters]

    labeled_rows = db.execute(
        select(ModelOutput.prediction, GroundTruth.true_label, ModelOutput.confidence)
        .join(GroundTruth, GroundTruth.output_id == ModelOutput.output_id)
        .where(and_(*base_filters))
    ).all()

    pairs = [(pred, truth, conf) for pred, truth, conf in labeled_rows]

    if not pairs:
        raise ValueError("No labeled samples found for evaluation window")

    accuracy = compute_accuracy(pairs)
    precision, recall, f1 = compute_macro_precision_recall_f1(pairs)
    calibration_error = compute_calibration_error(pairs)

    judge_rows = db.execute(
        select(JudgeScore.agreement_with_truth)
        .join(ModelOutput, ModelOutput.output_id == JudgeScore.output_id)
        .where(and_(*base_filters))
    ).scalars()
    judge_values = [1.0 if value else 0.0 for value in judge_rows]
    judge_agreement = sum(judge_values) / len(judge_values) if judge_values else 0.0

    decision_quality = compute_decision_quality_score(f1, calibration_error, judge_agreement)

    db.add(
        EvalMetric(
            metric_time=datetime.now(UTC),
            model_name=model_name,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1=f1,
            calibration_error=calibration_error,
            decision_quality_score=decision_quality,
        )
    )
    db.commit()

    return {
        "total_labeled_samples": len(pairs),
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "calibration_error": calibration_error,
        "judge_agreement_rate": judge_agreement,
        "decision_quality_score": decision_quality,
    }
