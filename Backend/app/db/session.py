from contextlib import contextmanager
from typing import Generator

from sqlmodel import SQLModel, Session, create_engine

from app.core.config import settings


engine = create_engine(settings.DATABASE_URL, echo=False)


def init_db():
    # Importar modelos antes de crear tablas
    import app.db.models.catalogo  # noqa: F401
    import app.db.models.auth  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
