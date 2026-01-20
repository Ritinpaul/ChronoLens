from collections import defaultdict


def _safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def compute_accuracy(pairs: list[tuple[str, str, float]]) -> float:
    if not pairs:
        return 0.0
    correct = sum(1 for pred, truth, _ in pairs if pred == truth)
    return _safe_div(correct, len(pairs))


def compute_macro_precision_recall_f1(
    pairs: list[tuple[str, str, float]],
) -> tuple[float, float, float]:
    if not pairs:
        return 0.0, 0.0, 0.0

    labels = sorted({truth for _, truth, _ in pairs} | {pred for pred, _, _ in pairs})
    if not labels:
        return 0.0, 0.0, 0.0

    precision_values: list[float] = []
    recall_values: list[float] = []
    f1_values: list[float] = []

    for label in labels:
        tp = sum(1 for pred, truth, _ in pairs if pred == label and truth == label)
        fp = sum(1 for pred, truth, _ in pairs if pred == label and truth != label)
        fn = sum(1 for pred, truth, _ in pairs if pred != label and truth == label)

        precision = _safe_div(tp, tp + fp)
        recall = _safe_div(tp, tp + fn)
        f1 = _safe_div(2 * precision * recall, precision + recall)

        precision_values.append(precision)
        recall_values.append(recall)
        f1_values.append(f1)

    precision_macro = sum(precision_values) / len(precision_values)
    recall_macro = sum(recall_values) / len(recall_values)
    f1_macro = sum(f1_values) / len(f1_values)
    return precision_macro, recall_macro, f1_macro


def compute_calibration_error(pairs: list[tuple[str, str, float]], bins: int = 10) -> float:
    if not pairs:
        return 0.0

    bucket_correctness: dict[int, list[int]] = defaultdict(list)
    bucket_confidence: dict[int, list[float]] = defaultdict(list)

    for pred, truth, confidence in pairs:
        clipped = min(max(confidence, 0.0), 1.0)
        bucket = min(int(clipped * bins), bins - 1)
        bucket_correctness[bucket].append(1 if pred == truth else 0)
        bucket_confidence[bucket].append(clipped)

    total = len(pairs)
    ece = 0.0
    for bucket in range(bins):
        if not bucket_correctness[bucket]:
            continue
        avg_acc = sum(bucket_correctness[bucket]) / len(bucket_correctness[bucket])
        avg_conf = sum(bucket_confidence[bucket]) / len(bucket_confidence[bucket])
        weight = len(bucket_correctness[bucket]) / total
        ece += abs(avg_acc - avg_conf) * weight
    return ece


def compute_decision_quality_score(
    f1: float, calibration_error: float, judge_agreement: float
) -> float:
    quality = (0.7 * f1) + (0.2 * (1.0 - calibration_error)) + (0.1 * judge_agreement)
    return min(max(quality, 0.0), 1.0)
