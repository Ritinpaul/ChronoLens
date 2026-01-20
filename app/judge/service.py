from __future__ import annotations

import json
import random
from datetime import datetime
from pathlib import Path

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.models import GroundTruth, JudgeScore, ModelOutput
from app.judge.client import build_judge_client


def _build_time_filters(start_time: datetime | None, end_time: datetime | None):
    filters = []
    if start_time is not None:
        filters.append(ModelOutput.created_at >= start_time)
    if end_time is not None:
        filters.append(ModelOutput.created_at <= end_time)
    return filters


def _sample_candidates(rows: list, strategy: str, volume: int) -> list:
    if strategy == "all":
        return rows

    if strategy == "latest":
        rows_sorted = sorted(rows, key=lambda item: item[3], reverse=True)
        return rows_sorted[:volume]

    if len(rows) <= volume:
        return rows
    return random.sample(rows, volume)


def run_judge(
    db: Session,
    model_name: str,
    sample_strategy: str,
    volume: int,
    start_time: datetime | None,
    end_time: datetime | None,
) -> dict[str, float | int | str]:
    settings = get_settings()
    judge_client = build_judge_client(settings.openai_api_key, settings.openai_model)
    threshold = settings.judge_threshold

    filters = [ModelOutput.model_name == model_name, *_build_time_filters(start_time, end_time)]

    rows = db.execute(
        select(
            ModelOutput.output_id,
            ModelOutput.input_payload,
            ModelOutput.prediction,
            ModelOutput.created_at,
            ModelOutput.confidence,
            GroundTruth.true_label,
        )
        .join(GroundTruth, GroundTruth.output_id == ModelOutput.output_id)
        .where(and_(*filters))
    ).all()

    if not rows:
        raise ValueError("No labeled records available for judge run")

    selected = _sample_candidates(rows, sample_strategy, volume)

    agreements = []
    llm_model_used = "unknown"
    for output_id, payload, prediction, _, confidence, true_label in selected:
        record = {
            "output_id": output_id,
            "input_payload": payload,
            "prediction": prediction,
            "confidence": confidence,
            "true_label": true_label,
        }
        judge_result = judge_client.judge(record)
        llm_model_used = judge_result.llm_model
        actual_correct = str(prediction).strip().lower() == str(true_label).strip().lower()
        judge_verdict = judge_result.score >= threshold
        agreement = judge_verdict == actual_correct
        agreements.append(1.0 if agreement else 0.0)

        db.add(
            JudgeScore(
                output_id=output_id,
                llm_model=judge_result.llm_model,
                score=judge_result.score,
                rationale=judge_result.rationale,
                agreement_with_truth=agreement,
            )
        )

    db.commit()

    agreement_rate = sum(agreements) / len(agreements)

    return {
        "processed": len(selected),
        "stored": len(selected),
        "agreement_rate": agreement_rate,
        "llm_model": llm_model_used,
    }


def _load_gold_dataset(gold_dataset_path: str) -> list[dict]:
    path = Path(gold_dataset_path)
    if not path.exists():
        raise FileNotFoundError(f"Gold dataset not found: {gold_dataset_path}")

    records: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def validate_judge(gold_dataset_path: str) -> dict[str, float | int | bool]:
    settings = get_settings()
    judge_client = build_judge_client(settings.openai_api_key, settings.openai_model)

    records = _load_gold_dataset(gold_dataset_path)
    if not records:
        raise ValueError("Gold dataset is empty")

    scores: list[tuple[float, int]] = []
    for record in records:
        result = judge_client.judge(record)
        expected = int(
            record.get(
                "expected_judge_verdict",
                1 if record.get("prediction") == record.get("true_label") else 0,
            )
        )
        scores.append((result.score, expected))

    best_threshold = 0.5
    best_agreement = 0.0

    for threshold in [x / 100 for x in range(10, 91, 5)]:
        matches = 0
        for score, expected in scores:
            verdict = 1 if score >= threshold else 0
            if verdict == expected:
                matches += 1
        agreement = matches / len(scores)
        if agreement > best_agreement:
            best_agreement = agreement
            best_threshold = threshold

    return {
        "evaluated_records": len(scores),
        "best_threshold": best_threshold,
        "agreement_rate": best_agreement,
        "meets_target": best_agreement >= 0.9,
    }
