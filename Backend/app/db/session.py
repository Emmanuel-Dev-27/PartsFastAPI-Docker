from contextlib import contextmanager
from typing import Generator
import logging
from urllib.parse import urlparse
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from sqlmodel import SQLModel, Session, create_engine

from app.core.config import settings


logger = logging.getLogger(__name__)

engine = create_engine(settings.DATABASE_URL, echo=False)


def create_db_if_not_exists():
    url = urlparse(settings.DATABASE_URL)
    # Only check for postgresql
    if url.scheme not in ["postgresql", "postgres"]:
        return

    dbname = url.path[1:]
    user = url.username
    password = url.password
    host = url.hostname
    port = url.port
    
    try:
        # Connect to 'postgres' system database
        con = psycopg2.connect(
            dbname='postgres', 
            user=user, 
            host=host, 
            password=password, 
            port=port
        )
        con.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = con.cursor()
        
        # Check existence
        cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{dbname}'")
        exists = cur.fetchone()
        
        if not exists:
            logger.info(f"Database '{dbname}' does not exist. Creating...")
            # Create database
            cur.execute(f"CREATE DATABASE {dbname}")
            logger.info(f"Database '{dbname}' created successfully.")
        else:
            logger.info(f"Database '{dbname}' already exists.")
        
        cur.close()
        con.close()
    except Exception as e:
        logger.error(f"Error checking/creating database: {e}")
        # Continue and let SQLAlchemy fail if it must


def apply_manual_migrations(engine):
    """Añade manualmente columnas si no existen usando inspección de SQLAlchemy"""
    from sqlalchemy import inspect, text
    
    inspector = inspect(engine)
    if 'producto' not in inspector.get_table_names():
        return

    columns = [c['name'] for c in inspector.get_columns('producto')]
    
    with engine.begin() as conn:
        if 'descripcion' not in columns:
            logger.info("Añadiendo columna 'descripcion' a tabla 'producto'...")
            conn.execute(text("ALTER TABLE producto ADD COLUMN descripcion VARCHAR(1000)"))
        
        if 'imagen_url' not in columns:
            logger.info("Añadiendo columna 'imagen_url' a tabla 'producto'...")
            conn.execute(text("ALTER TABLE producto ADD COLUMN imagen_url VARCHAR(500)"))

def init_db():
    # Ensure DB exists before creating tables
    create_db_if_not_exists()

    # Import models before creating tables
    import app.db.models.catalogo  # noqa: F401
    import app.db.models.auth  # noqa: F401
    
    # Aplicar parches manuales a tablas existentes
    try:
        apply_manual_migrations(engine)
    except Exception as e:
        logger.error(f"Error en migración manual: {e}")
    
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
