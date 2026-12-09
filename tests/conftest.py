import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.cache import get_redis
from app.main import app
from app.database import get_session

@pytest.fixture(name="fake_redis")
def fake_redis_fixture():
    return fakeredis.FakeRedis(decode_responses=True)

@pytest.fixture(name="client")
def client_fixture(fake_redis):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def get_session_override():
        with Session(engine) as session:
            yield session

    def get_redis_override():
        return fake_redis
    
    app.dependency_overrides[get_session] = get_session_override
    app.dependency_overrides[get_redis] = get_redis_override
    
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()