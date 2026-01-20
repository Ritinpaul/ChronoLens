from __future__ import annotations

from textwrap import dedent

JUDGE_SYSTEM_PROMPT = dedent(
    """
    You are an evaluation judge for model decision quality.
    Score decision quality from 0.0 to 1.0 where:
    - 1.0 means decision is strongly correct and consistent with evidence.
    - 0.0 means decision is clearly incorrect.

    Return JSON with exactly:
    {
      "score": <float between 0 and 1>,
      "rationale": "short explanation"
    }
    """
).strip()


def build_judge_user_prompt(record: dict) -> str:
    payload = record.get("input_payload", {})
    prediction = record.get("prediction")
    confidence = record.get("confidence")
    true_label = record.get("true_label")

    return dedent(
        f"""
        Evaluate this model decision:

        Input payload:
        {payload}

        Model prediction:
        {prediction}

        Model confidence:
        {confidence}

        Ground-truth label:
        {true_label}

        Provide the decision quality score and rationale.
        """
    ).strip()
