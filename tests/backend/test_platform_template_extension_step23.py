from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_platform_template_read_api_returns_xiaohongshu_template() -> None:
    response = client.get("/platform-templates/xiaohongshu")

    assert response.status_code == 200
    payload = response.json()
    dimension_keys = {dimension["key"] for dimension in payload["scoring_dimensions"]}

    assert payload["platform"] == "xiaohongshu"
    assert "title_attractiveness" in dimension_keys
    assert "risk_control" in dimension_keys
    assert payload["risk_rules"]
    assert payload["prompt_fragments"]["evaluation_focus"]


def test_missing_platform_template_api_returns_clear_error() -> None:
    response = client.get("/platform-templates/does-not-exist")

    assert response.status_code == 404
    payload = response.json()

    assert payload["error"]["code"] == "HTTP_404"
    assert "does-not-exist" in payload["error"]["message"]
