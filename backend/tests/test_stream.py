def test_query_stream_endpoint(test_client):
    response = test_client.post(
        "/query/stream",
        json={"query": "What are the prerequisites for CS101?"}
    )
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "data:" in response.text
