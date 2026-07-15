import pytest


@pytest.fixture(autouse=True)
def default_tests_to_mock_llm(monkeypatch):
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
