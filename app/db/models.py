from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ModelOutput(Base):
    __tablename__ = "model_outputs"

    output_id: Mapped[str] = mapped_column(
        String(64), primary_key=True, default=lambda: uuid4().hex
    )
    model_name: Mapped[str] = mapped_column(String(128), index=True)
    input_payload: Mapped[dict] = mapped_column(JSON)
    prediction: Mapped[str] = mapped_column(String(128))
    confidence: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )


class GroundTruth(Base):
    __tablename__ = "ground_truth"

    gt_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid4().hex)
    output_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("model_outputs.output_id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )
    true_label: Mapped[str] = mapped_column(String(128))
    adjudicated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )


class EvalMetric(Base):
    __tablename__ = "eval_metrics"

    metric_id: Mapped[str] = mapped_column(
        String(64), primary_key=True, default=lambda: uuid4().hex
    )
    metric_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )
    model_name: Mapped[str] = mapped_column(String(128), index=True)
    accuracy: Mapped[float] = mapped_column(Float)
    precision: Mapped[float] = mapped_column(Float)
    recall: Mapped[float] = mapped_column(Float)
    f1: Mapped[float] = mapped_column(Float)
    calibration_error: Mapped[float] = mapped_column(Float)
    decision_quality_score: Mapped[float] = mapped_column(Float)


class JudgeScore(Base):
    __tablename__ = "judge_scores"

    judge_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid4().hex)
    output_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("model_outputs.output_id", ondelete="CASCADE"), index=True
    )
    llm_model: Mapped[str] = mapped_column(String(128))
    score: Mapped[float] = mapped_column(Float)
    rationale: Mapped[str] = mapped_column(Text)
    agreement_with_truth: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )


class EmbeddingDrift(Base):
    __tablename__ = "embedding_drift"

    drift_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid4().hex)
    drift_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )
    cohort_name: Mapped[str] = mapped_column(String(128), index=True)
    centroid_shift: Mapped[float] = mapped_column(Float)
    nn_distance_shift: Mapped[float] = mapped_column(Float)
    distribution_shift: Mapped[float] = mapped_column(Float)
    drift_score: Mapped[float] = mapped_column(Float)


class Alert(Base):
    __tablename__ = "alerts"

    alert_id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid4().hex)
    alert_type: Mapped[str] = mapped_column(String(128), index=True)
    severity: Mapped[str] = mapped_column(String(32), index=True)
    metric_name: Mapped[str] = mapped_column(String(128), index=True)
    threshold: Mapped[float] = mapped_column(Float)
    actual_value: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )
