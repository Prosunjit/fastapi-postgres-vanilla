import pytest
import asyncio
from fastapi.testclient import TestClient
from src.main import app
from src.database import db_manager


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def db_connection():
    """Create a database connection for testing."""
    with db_manager.get_cursor() as cursor:
        yield cursor 