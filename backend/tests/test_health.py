def test_health_endpoint(test_client):
    """Test health check route returns healthy status.

    Note: 'available' for qdrant service reflects FakeVectorStore.is_available() returning True in testing mode.
    This guarantees 100% offline isolation without making network connections to external services.
    """
    response = test_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "environment" in data
    assert data["environment"] == "testing"
    assert "services" in data
    assert data["services"]["qdrant"] == "available"
