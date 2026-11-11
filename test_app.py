import os
import pytest
os.environ["DATABASE_URL"] = "sqlite://"

# Used to ignore warnings created from Supabase
pytestmark = [
    pytest.mark.filterwarnings("ignore:The 'timeout' parameter is deprecated:DeprecationWarning"),
    pytest.mark.filterwarnings("ignore:The 'verify' parameter is deprecated:DeprecationWarning"),
    pytest.mark.filterwarnings(
        "ignore:datetime\\.datetime\\.utcnow\\(\\) is deprecated:DeprecationWarning:sqlalchemy\\.sql\\.schema"
    )
]

from io import BytesIO
from unittest.mock import patch
from app import app, db, Item
from models import User

# Tests used for login, registration, and authentication.
def test_registration_creates_a_user(client):
    response = client.post("/register", data={
        "name": "New User",
        "email": "new@example.com",
        "password": "password123",
        "confirm_password": "password123",
    })

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    with app.app_context():
        user = User.query.filter_by(email="new@example.com").first()
        assert user is not None
        assert user.name == "New User"
        assert user.password_hash != "password123"

# This is a test to make sure that the registration page does not allow invalid data to be submitted.
def test_registration_rejects_invalid_data(client):
    response = client.post("/register", data={
        "name": "New User",
        "email": "not-an-email",
        "password": "short",
        "confirm_password": "different",
    })

    assert response.status_code == 200
    assert b"Please enter a valid email" in response.data

    with app.app_context():
        assert User.query.count() == 0

# Tests used for making sure that the login page only accepts valid credentials.
def test_login_accepts_valid_credentials(client, test_user):
    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "password123",
    })

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert client.get("/").status_code == 200


def test_login_rejects_invalid_credentials(client, test_user):
    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "wrong-password",
    })

    assert response.status_code == 200
    assert b"Invalid email or password" in response.data
    assert client.get("/").status_code == 302

# Test to make sure a user is logged in before they can enter the home page.
def test_unauthenticated_user_is_redirected_to_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/login?next=")

# Test to make sure that a logged out user is redirected to the login page.
def test_logout_ends_the_authenticated_session(logged_in_client):
    response = logged_in_client.get("/logout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    assert logged_in_client.get("/").status_code == 302

# Test to make sure that outfits and clothing are associated to the correct users.
def test_users_cannot_access_another_users_clothing(logged_in_client, test_user):
    with app.app_context():
        other_user = User(
            email="other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(other_user)
        db.session.flush()

        foreign_item = Item(
            item_name="Private Shirt",
            image_name="https://example.com/private-shirt.jpg",
            user_id=other_user.id,
        )
        db.session.add(foreign_item)
        db.session.commit()
        foreign_item_id = foreign_item.id

    home_response = logged_in_client.get("/")
    assert b"Private Shirt" not in home_response.data

    outfit_response = logged_in_client.post("/save-outfit", json={
        "name": "Unauthorized Outfit",
        "items": [{
            "item_id": foreign_item_id,
            "position_x": 10,
            "position_y": 20,
        }],
    })
    assert outfit_response.status_code == 400
    assert b"your own closet" in outfit_response.data

def test_home_page_loads(logged_in_client):
    response = logged_in_client.get("/")
    assert response.status_code == 200

def test_about_page_loads():
    client = app.test_client()
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About Dress Me Up" in response.data

def test_empty_closet_shows_message(logged_in_client):
    with app.app_context():
        Item.query.delete()
        db.session.commit()
    response = logged_in_client.get("/")
    assert response.status_code == 200
    assert b"Your closet is waiting" in response.data

def test_item_without_photo_is_not_saved(logged_in_client):
    response = logged_in_client.post("/", data={"itemName": "Shirt Without Photo"}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert Item.query.filter_by(item_name="Shirt Without Photo").first() is None

def test_item_with_photo_is_saved(logged_in_client, test_user):
    data = {
        "itemName": "Blue Shirt",
        "imageFile": (BytesIO(b"fake image content"), "test_shirt.jpg"),
    }

    with patch("services.get_supabase") as mock_get_supabase:
        mock_supabase = mock_get_supabase.return_value
        mock_bucket = mock_supabase.storage.from_.return_value
        mock_bucket.get_public_url.return_value = (
            "https://example.supabase.co/storage/v1/object/public/"
            "clothing-images/test_shirt.jpg"
        )

        response = logged_in_client.post(
            "/",
            data=data,
            content_type="multipart/form-data",
            follow_redirects=True,
        )

    assert response.status_code == 200
    assert b"Blue Shirt" in response.data

    with app.app_context():
        item = Item.query.filter_by(item_name="Blue Shirt").first()
        assert item is not None
        assert item.image_name.startswith("https://example.supabase.co/")
        assert item.user_id == test_user