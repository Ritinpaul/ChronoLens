def test_prediction_and_ground_truth_ingestion(client):
    prediction_payload = {
        "records": [
            {
                "output_id": "o1",
                "model_name": "fraud-v1",
                "input_payload": {"amount": 200},
                "prediction": "clean",
                "confidence": 0.9,
            },
            {
                "output_id": "o2",
                "model_name": "fraud-v1",
                "input_payload": {"amount": 2000},
                "prediction": "flag",
                "confidence": 0.7,
            },
            {
                "output_id": "o1",
                "model_name": "fraud-v1",
                "input_payload": {"amount": 300},
                "prediction": "clean",
                "confidence": 0.8,
            },
        ]
    }

    pred_res = client.post("/ingest/predictions", json=prediction_payload)
    assert pred_res.status_code == 200
    assert pred_res.json() == {"accepted": 2, "rejected": 1}

    gt_payload = {
        "records": [
            {"output_id": "o1", "true_label": "clean"},
            {"output_id": "missing", "true_label": "flag"},
        ]
    }

    gt_res = client.post("/ingest/ground-truth", json=gt_payload)
    assert gt_res.status_code == 200
    assert gt_res.json() == {"matched": 1, "unmatched": 1}
