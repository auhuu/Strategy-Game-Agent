from pathlib import Path

from backend.app.core.config import get_settings
from backend.app.db.session import Base, engine
from backend.app import models  # noqa: F401


def init_db() -> None:
    """Create local development tables when Alembic has not been run yet."""
    database_url = get_settings().database_url
    if database_url.startswith("sqlite:///"):
        database_path = database_url.replace("sqlite:///", "", 1)
        if database_path and database_path != ":memory:":
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
