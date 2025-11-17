"""
Configuração de fixtures para os testes
"""
import pytest
from starlette.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.models.user import User
from app.models.reservation import Reservation
from app import auth
import sys
from unittest.mock import patch


# Banco de dados SQLite em memória para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Cria um banco de dados limpo para cada teste"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Cria um cliente de teste FastAPI"""
    # Importar app aqui para evitar problemas com lifespan
    from app.main import app
    
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    # Mock do init_db para não tentar criar o banco real
    with patch('app.main.init_db'):
        app.dependency_overrides[get_db] = override_get_db
        # TestClient aceita app como primeiro argumento posicional (não nomeado)
        test_client = TestClient(app)
        yield test_client
        app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    """Cria um usuário de teste"""
    hashed_password = auth.get_password_hash("testpassword123")
    user = User(
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_user2(db):
    """Cria um segundo usuário de teste"""
    hashed_password = auth.get_password_hash("testpassword123")
    user = User(
        username="testuser2",
        email="test2@example.com",
        full_name="Test User 2",
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers(client, test_user):
    """Retorna headers de autenticação para o usuário de teste"""
    response = client.post(
        "/api/auth/login",
        data={
            "username": test_user.username,
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers_user2(client, test_user2):
    """Retorna headers de autenticação para o segundo usuário de teste"""
    response = client.post(
        "/api/auth/login",
        data={
            "username": test_user2.username,
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_location(db):
    """Cria um local de teste"""
    from app.models.location import Location
    location = Location(name="Auditório Principal", description="Teste")
    db.add(location)
    db.commit()
    db.refresh(location)
    return location


@pytest.fixture
def test_room(db, test_location):
    """Cria uma sala de teste"""
    from app.models.room import Room
    room = Room(name="Sala 1", location_id=test_location.id, description="Teste")
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@pytest.fixture
def test_room2(db, test_location):
    """Cria uma segunda sala de teste"""
    from app.models.room import Room
    room = Room(name="Sala 2", location_id=test_location.id, description="Teste")
    db.add(room)
    db.commit()
    db.refresh(room)
    return room

