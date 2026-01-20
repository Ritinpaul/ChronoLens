from app.judge.service import validate_judge

if __name__ == "__main__":
    result = validate_judge("data/sample/judge_gold.jsonl")
    print("Judge validation result:")
    for key, value in result.items():
        print(f"- {key}: {value}")
