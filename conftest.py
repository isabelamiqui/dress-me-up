import os

# Used to tell application to use a fake database for testing.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest
from werkzeug.security import generate_password_hash

from app import app, db
from models import User

# Login details used by the test user.
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "password123"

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

# Used to create a user in the test database. Returns the user's id.
@pytest.fixture
def test_user():
    with app.app_context():
        user = User(
            email=TEST_EMAIL,
            name="Test User",
            password_hash=generate_password_hash(TEST_PASSWORD)
        )
        db.session.add(user)
        db.session.commit()
        return user.id

# Used to create a test client that is already logged in as the test user.
@pytest.fixture
def logged_in_client(client, test_user):
    client.post("/login", data={"email": TEST_EMAIL, "password": TEST_PASSWORD})
    return client