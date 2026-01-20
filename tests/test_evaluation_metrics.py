from app.evaluation.metrics import (
    compute_accuracy,
    compute_calibration_error,
    compute_decision_quality_score,
    compute_macro_precision_recall_f1,
)


def test_metric_formulas():
    pairs = [
        ("yes", "yes", 0.9),
        ("no", "yes", 0.8),
        ("no", "no", 0.7),
        ("yes", "no", 0.6),
    ]

    accuracy = compute_accuracy(pairs)
    precision, recall, f1 = compute_macro_precision_recall_f1(pairs)
    calibration_error = compute_calibration_error(pairs)
    score = compute_decision_quality_score(f1, calibration_error, judge_agreement=1.0)

    assert accuracy == 0.5
    assert precision == 0.5
    assert recall == 0.5
    assert f1 == 0.5
    assert 0.0 <= calibration_error <= 1.0
    assert 0.0 <= score <= 1.0
