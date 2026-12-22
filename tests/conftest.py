import pytest

from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from app.dependencies.auth import get_current_user
from app.main import app
from app.database.base import Base
from app.database.connection import get_db
from app.database.test_connection import test_engine

from app.core.security import hash_password

# Models import karna zaroori hai,
# taaki Base.metadata mein unki tables register ho jayein.
from app.modules.users.model import User
from app.modules.profiles.model import Profile
from app.modules.banks.model import Bank
from app.modules.branches.model import Branch
from app.modules.accounts.model import Account


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()

    db = Session(bind=connection)

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        # transaction.commit()
        connection.close()


@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):

    user = User(
        full_name="Test User",
        email="testuser@example.com",
        phone="9876543210",
        hashed_password=hash_password("Test@123"),
        role="customer",
        is_active=True,
        is_verified=True
    )

    db_session.add(user)
    db_session.flush()

    return user    

@pytest.fixture
def admin_user(db_session):
    user = User(
        full_name="Test Admin",
        email="admin@example.com",
        phone="9876543211",
        hashed_password=hash_password("Admin@123"),
        role="admin",
        is_active=True,
        is_verified=True
    )

    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def admin_client(client, admin_user):
    app.dependency_overrides[get_current_user] = lambda: admin_user
    yield client
    app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def customer_client(client, test_user):
    app.dependency_overrides[get_current_user] = lambda: test_user
    yield client
    app.dependency_overrides.pop(get_current_user, None)