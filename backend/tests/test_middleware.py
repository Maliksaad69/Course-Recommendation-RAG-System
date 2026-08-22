def test_request_id_middleware(test_client):
    response = test_client.get("/health")
    assert response.status_code == 200
    assert "x-request-id" in response.headers
