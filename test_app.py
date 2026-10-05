import os
from io import BytesIO
os.environ["DATABASE_URL"] = "sqlite://"

from app import app, db, Item

def test_home_page_loads():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200

def test_about_page_loads():
    client = app.test_client()
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About Dress Me Up" in response.data

def test_empty_closet_shows_message():
    with app.app_context():
        Item.query.delete()
        db.session.commit()
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Your closet is waiting" in response.data

def test_item_without_photo_is_not_saved():
    client = app.test_client()
    response = client.post("/", data={"itemName": "Shirt Without Photo"}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert Item.query.filter_by(item_name="Shirt Without Photo").first() is None

def test_item_with_photo_is_saved():
    client = app.test_client()
    data = {
        "itemName": "Blue Shirt",
        "imageFile": (BytesIO(b"fake image content"), "test_shirt.jpg"),
    }
    response = client.post("/", data=data, content_type="multipart/form-data", follow_redirects=True)
    assert response.status_code == 200
    assert b"Blue Shirt" in response.data
    with app.app_context():
        assert Item.query.filter_by(item_name="Blue Shirt").first() is not None
    os.remove("static/uploads/test_shirt.jpg")