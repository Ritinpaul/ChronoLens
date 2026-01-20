def test_phase1_phase2_flow(client):
    predictions = {
        "records": [
            {
                "output_id": "p1",
                "model_name": "monitor-v1",
                "input_payload": {"tx": 1},
                "prediction": "approve",
                "confidence": 0.9,
            },
            {
                "output_id": "p2",
                "model_name": "monitor-v1",
                "input_payload": {"tx": 2},
                "prediction": "deny",
                "confidence": 0.8,
            },
            {
                "output_id": "p3",
                "model_name": "monitor-v1",
                "input_payload": {"tx": 3},
                "prediction": "approve",
                "confidence": 0.6,
            },
            {
                "output_id": "p4",
                "model_name": "monitor-v1",
                "input_payload": {"tx": 4},
                "prediction": "deny",
                "confidence": 0.95,
            },
        ]
    }
    truths = {
        "records": [
            {"output_id": "p1", "true_label": "approve"},
            {"output_id": "p2", "true_label": "approve"},
            {"output_id": "p3", "true_label": "approve"},
            {"output_id": "p4", "true_label": "deny"},
        ]
    }

    ingest_pred_res = client.post("/ingest/predictions", json=predictions)
    ingest_truth_res = client.post("/ingest/ground-truth", json=truths)
    assert ingest_pred_res.status_code == 200
    assert ingest_truth_res.status_code == 200

    eval_before_judge = client.post("/evaluate/run", json={"model_name": "monitor-v1"})
    assert eval_before_judge.status_code == 200

    judge_run = client.post(
        "/judge/run",
        json={"model_name": "monitor-v1", "sample_strategy": "all", "volume": 10},
    )
    assert judge_run.status_code == 200

    eval_after_judge = client.post("/evaluate/run", json={"model_name": "monitor-v1"})
    assert eval_after_judge.status_code == 200

    eval_body = eval_after_judge.json()
    assert eval_body["total_labeled_samples"] == 4
    assert 0.0 <= eval_body["accuracy"] <= 1.0
    assert 0.0 <= eval_body["precision"] <= 1.0
    assert 0.0 <= eval_body["recall"] <= 1.0
    assert 0.0 <= eval_body["f1"] <= 1.0
    assert 0.0 <= eval_body["calibration_error"] <= 1.0
    assert 0.0 <= eval_body["judge_agreement_rate"] <= 1.0
    assert 0.0 <= eval_body["decision_quality_score"] <= 1.0
