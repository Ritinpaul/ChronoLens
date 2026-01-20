def _seed_predictions_and_truth(client):
    predictions = {
        "records": [
            {
                "output_id": "j1",
                "model_name": "risk-v1",
                "input_payload": {"id": 1},
                "prediction": "approve",
                "confidence": 0.95,
            },
            {
                "output_id": "j2",
                "model_name": "risk-v1",
                "input_payload": {"id": 2},
                "prediction": "deny",
                "confidence": 0.75,
            },
            {
                "output_id": "j3",
                "model_name": "risk-v1",
                "input_payload": {"id": 3},
                "prediction": "approve",
                "confidence": 0.6,
            },
            {
                "output_id": "j4",
                "model_name": "risk-v1",
                "input_payload": {"id": 4},
                "prediction": "deny",
                "confidence": 0.9,
            },
        ]
    }
    truths = {
        "records": [
            {"output_id": "j1", "true_label": "approve"},
            {"output_id": "j2", "true_label": "approve"},
            {"output_id": "j3", "true_label": "approve"},
            {"output_id": "j4", "true_label": "deny"},
        ]
    }

    client.post("/ingest/predictions", json=predictions)
    client.post("/ingest/ground-truth", json=truths)


def test_judge_run_and_validation(client):
    _seed_predictions_and_truth(client)

    run_payload = {
        "model_name": "risk-v1",
        "sample_strategy": "all",
        "volume": 10,
    }

    run_res = client.post("/judge/run", json=run_payload)
    assert run_res.status_code == 200

    run_body = run_res.json()
    assert run_body["processed"] == 4
    assert run_body["stored"] == 4
    assert run_body["agreement_rate"] == 1.0
    assert run_body["llm_model"] == "heuristic-local"

    validate_res = client.post(
        "/judge/validate", json={"gold_dataset_path": "data/sample/judge_gold.jsonl"}
    )
    assert validate_res.status_code == 200

    validate_body = validate_res.json()
    assert validate_body["evaluated_records"] >= 1
    assert validate_body["agreement_rate"] >= 0.9
    assert validate_body["meets_target"] is True
