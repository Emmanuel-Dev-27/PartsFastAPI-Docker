import pytest
from sqlmodel import Session, SQLModel, create_engine
from fastapi.testclient import TestClient
from app.main import app as fastapi_app
from app.db.session import get_session
from app.db.models import auth, catalogo, cliente, inventario, proveedor, venta, log
from app.auth.security import create_access_token, get_password_hash
from app.db.models.auth import User, UserRole

# USAR SQLITE EN ARCHIVO PARA TESTS (Evita pérdida de datos entre conexiones)
sqlite_url = "sqlite:///test.db"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

# PARCHEAR EL ENGINE GLOBAL PARA QUE TODA LA APP USE EL MISMO EN MEMORIA
from app.db import session as session_module
session_module.engine = engine

@pytest.fixture(name="session")
def session_fixture():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session
    
    fastapi_app.dependency_overrides[get_session] = get_session_override
    client = TestClient(fastapi_app)
    yield client
    fastapi_app.dependency_overrides.clear()

@pytest.fixture
def admin_user(session: Session):
    user = User(
        username="admin_test",
        email="admin@test.com",
        hashed_password=get_password_hash("password123"),
        role=UserRole.ADMIN,
        full_name="Admin Test"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@pytest.fixture
def admin_token(admin_user: User):
    return create_access_token(data={"sub": admin_user.username})

@pytest.fixture
def auth_headers(admin_token: str):
    return {"Authorization": f"Bearer {admin_token}"}
