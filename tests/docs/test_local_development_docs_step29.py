from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL_DEVELOPMENT_DOC = ROOT / "docs" / "local-development.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_local_development_doc_exists_and_lists_environment_setup() -> None:
    assert LOCAL_DEVELOPMENT_DOC.exists()
    text = read(LOCAL_DEVELOPMENT_DOC)

    assert "Copy-Item .\\.env.example .\\.env" in text
    assert "LLM_MOCK_ENABLED=true" in text
    assert "DATABASE_URL=sqlite:///./data/app.db" in text
    assert "NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" in text
    assert "OPENAI_MODEL=gpt-4.1" in text
    assert "不要提交 `.env`" in text


def test_local_development_doc_lists_backend_frontend_and_database_commands() -> None:
    text = read(LOCAL_DEVELOPMENT_DOC)

    assert ".\\.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000" in text
    assert "Invoke-RestMethod http://localhost:8000/health" in text
    assert "Invoke-RestMethod http://localhost:8000/platform-templates/xiaohongshu" in text
    assert ".\\.venv\\Scripts\\python.exe -m alembic -c .\\backend\\alembic.ini upgrade head" in text
    assert "pnpm install" in text
    assert "pnpm dev" in text
    assert "http://localhost:3000" in text


def test_local_development_doc_explains_tests_and_history_page() -> None:
    text = read(LOCAL_DEVELOPMENT_DOC)

    assert ".\\.venv\\Scripts\\python.exe -m pytest .\\tests" in text
    assert "152 passed" in text
    assert ".\\.venv\\Scripts\\python.exe -m pytest .\\tests\\backend" in text
    assert ".\\.venv\\Scripts\\python.exe -m pytest .\\tests\\frontend" in text
    assert ".\\.venv\\Scripts\\python.exe -m pytest .\\tests\\e2e" in text
    assert "http://localhost:3000/history" in text
    assert "查看详情" in text
