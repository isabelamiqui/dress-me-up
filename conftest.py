import os

# Used to tell application to use a fake database for testing.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest

from app import app, db

# Used to give a clean database for each test.
@pytest.fixture(autouse=True)
def clean_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

    yield

    with app.app_context():
        db.session.remove()
        db.drop_all()

# Used to create a test client.
@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()