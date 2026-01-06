import os
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine

from app.core.config import DATABASE_URL
from app.db.models import Collaboration, Idea, RefreshToken, User
from app.db.session import get_session
from app.main import app

test_db_url = "sqlite:///./test.db"
test_engine = create_engine(test_db_url, connect_args={"check_same_thread": False})


@pytest.fixture(scope="function", autouse=True)
def setup_test_db():
    if os.path.exists("test.db"):
        os.remove("test.db")
    SQLModel.metadata.create_all(test_engine)
    yield
    SQLModel.metadata.drop_all(test_engine)
    if os.path.exists("test.db"):
        try:
            os.remove("test.db")
        except PermissionError:
            pass


def override_get_session():
    with Session(test_engine) as session:
        yield session


app.dependency_overrides[get_session] = override_get_session


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client

