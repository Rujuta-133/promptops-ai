import pytest
from backend.main import app
from backend.database.session import get_db
from backend.database.testing_database import override_get_db


@pytest.fixture
def test_app():
    app.dependency_overrides[get_db] = override_get_db

    yield app

    app.dependency_overrides.pop(get_db, None)

