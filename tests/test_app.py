"""Tests for the skillindex application."""

from src.app import app


def test_health() -> None:
    """Test health endpoint returns ok."""
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}