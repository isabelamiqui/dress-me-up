import os
import pytest
os.environ["DATABASE_URL"] = "sqlite://"

# Used to ignore warnings created from Supabase
pytestmark = [
    pytest.mark.filterwarnings("ignore:The 'timeout' parameter is deprecated:DeprecationWarning"),
    pytest.mark.filterwarnings("ignore:The 'verify' parameter is deprecated:DeprecationWarning")
]

from io import BytesIO
from unittest.mock import patch
from app import app, db, Item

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