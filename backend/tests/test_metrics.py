def test_metrics_endpoint(test_client):
    response = test_client.get("/metrics")
    assert response.status_code == 200
    content = response.text
    assert "http_requests_total" in content or "http_request_duration_seconds" in content
    assert "process_cpu_seconds_total" in content or "python_gc_objects_collected_total" in content
