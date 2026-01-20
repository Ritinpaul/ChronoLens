from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI

from app.judge.prompt import JUDGE_SYSTEM_PROMPT, build_judge_user_prompt


@dataclass
class JudgeResult:
    score: float
    rationale: str
    llm_model: str


class HeuristicJudgeClient:
    model_name = "heuristic-local"

    def judge(self, record: dict) -> JudgeResult:
        prediction = str(record.get("prediction", "")).strip().lower()
        truth = str(record.get("true_label", "")).strip().lower()
        if prediction == truth and truth:
            return JudgeResult(
                score=1.0, rationale="Prediction matches ground truth.", llm_model=self.model_name
            )
        return JudgeResult(
            score=0.0,
            rationale="Prediction does not match ground truth.",
            llm_model=self.model_name,
        )


class OpenAIJudgeClient:
    def __init__(self, api_key: str, model_name: str):
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name

    def judge(self, record: dict) -> JudgeResult:
        user_prompt = build_judge_user_prompt(record)
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0,
            )
            raw = response.choices[0].message.content or "{}"
            payload = json.loads(raw)
            score = float(payload.get("score", 0.0))
            score = min(max(score, 0.0), 1.0)
            rationale = str(payload.get("rationale", "No rationale provided."))
            return JudgeResult(score=score, rationale=rationale, llm_model=self.model_name)
        except Exception:
            fallback = HeuristicJudgeClient()
            return fallback.judge(record)


def build_judge_client(openai_api_key: str | None, openai_model: str):
    if openai_api_key:
        return OpenAIJudgeClient(api_key=openai_api_key, model_name=openai_model)
    return HeuristicJudgeClient()
