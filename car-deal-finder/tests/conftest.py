from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from deal_finder import models  # noqa: F401  (registers tables)
from deal_finder.db import Base, get_session
from deal_finder.main import app


@pytest.fixture
def session() -> Iterator[Session]:
    """A fresh in-memory SQLite database for each test (no Postgres needed)."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)
    with TestSession() as s:
        yield s
    engine.dispose()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def listing_payload() -> dict:
    return {
        "source": "manual",
        "source_id": "t-1",
        "year": 2017,
        "make": "Toyota",
        "model": "RAV4",
        "trim": "LE",
        "mileage": 70000,
        "price": 17000,
        "seller_type": "dealer",
    }
