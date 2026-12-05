# These tests are for the outfit builder and saved outfits pages.
from datetime import datetime
import re

import services
import pytest
from app import app, db
from models import Item, Outfit, OutfitItem

# Filters out warnings caused by Supabase and SQLAlchemy deprecations.
pytestmark = pytest.mark.filterwarnings(
    "ignore:datetime\\.datetime\\.utcnow\\(\\) is deprecated:DeprecationWarning:sqlalchemy\\.sql\\.schema"
)

# Helper functions to help the tests create items and outfits without going through the web interface.
def make_item(user_id, name="Black Sweater", url="https://example.com/sweater.jpg"):
    with app.app_context():
        item = Item(item_name=name, image_name=url, user_id=user_id)
        db.session.add(item)
        db.session.commit()
        return item.id

def entry(item_id, x=10, y=20):
    return {"item_id": item_id, "position_x": x, "position_y": y}

# Unit tests for the outfit builder and saved outfits pages.
def test_save_outfit_stores_name_and_item_positions(test_user):
    item_id = make_item(test_user)

    with app.app_context():
        services.save_outfit("Casual", [entry(item_id, x=10.5, y=20.0)], test_user)

        outfit = Outfit.query.one()
        link = OutfitItem.query.one()

        assert outfit.name == "Casual"
        assert outfit.user_id == test_user
        assert link.outfit_id == outfit.id
        assert link.item_id == item_id
        assert link.position_x == 10.5
        assert link.position_y == 20.0

# A test which is used to make sure that every item in an outfit is linked to the outfit in the database.
def test_save_outfit_links_every_item_to_the_outfit(test_user):
    shirt = make_item(test_user, "Shirt", "https://example.com/shirt.jpg")
    jeans = make_item(test_user, "Jeans", "https://example.com/jeans.jpg")

    with app.app_context():
        services.save_outfit("Two pieces", [entry(shirt), entry(jeans, x=50, y=150)], test_user)

        assert Outfit.query.count() == 1
        assert OutfitItem.query.count() == 2

# A test which is used to make sure that the outfits are returned in order of newest first.
def test_get_all_outfits_returns_newest_first(test_user):
    with app.app_context():
        db.session.add(Outfit(name="Old", created_at=datetime(2024, 1, 1), user_id=test_user))
        db.session.add(Outfit(name="New", created_at=datetime(2025, 6, 1), user_id=test_user))
        db.session.commit()

        names = [outfit.name for outfit in services.get_all_outfits(test_user)]

        assert names == ["New", "Old"]

# A test which is used to make sure that the get_all_outfits function does not return anything if no outfits are saved.
def test_get_all_outfits_is_empty_when_nothing_is_saved(test_user):
    with app.app_context():
        assert services.get_all_outfits(test_user) == []

# A test which is used to make sure that the get_all_items function returns every item in the closet for a user.
def test_get_all_items_returns_every_closet_item(test_user):
    make_item(test_user, "Shirt", "https://example.com/shirt.jpg")
    make_item(test_user, "Jeans", "https://example.com/jeans.jpg")

    with app.app_context():
        names = sorted(item.item_name for item in services.get_all_items(test_user))

        assert names == ["Jeans", "Shirt"]

# A test which is used to make sure that deleting an outfit deletes the link to the items, but doesn't delete the items themselves.
def test_deleting_an_outfit_removes_its_items_but_keeps_the_clothing(test_user):
    item_id = make_item(test_user)

    with app.app_context():
        outfit = services.save_outfit("Temporary", [entry(item_id)], test_user)

        db.session.delete(outfit)
        db.session.commit()

        assert OutfitItem.query.count() == 0
        assert Item.query.count() == 1

# Tests used for error handling and edge cases.
def test_save_outfit_rejects_an_empty_name(logged_in_client, test_user):
    item_id = make_item(test_user)

    response = logged_in_client.post("/save-outfit", json={"name": "", "items": [entry(item_id)]})

    assert response.status_code == 400
    assert "error" in response.get_json()
    with app.app_context():
        assert Outfit.query.count() == 0

# A test which is used to make sure that an outfit cannot be saved with no items.
def test_save_outfit_rejects_an_outfit_with_no_items(logged_in_client):
    response = logged_in_client.post("/save-outfit", json={"name": "Empty look", "items": []})

    assert response.status_code == 400
    assert "error" in response.get_json()
    with app.app_context():
        assert Outfit.query.count() == 0

# Test used for checking that a failed save does not leave a half-saved outfit in the database.
def test_failed_save_does_not_leave_a_half_saved_outfit(logged_in_client, test_user):
    item_id = make_item(test_user)

    response = logged_in_client.post("/save-outfit", json={
        "name": "Broken look",
        "items": [{"item_id": item_id}],
    })

    assert response.status_code >= 400
    with app.app_context():
        assert Outfit.query.count() == 0
        assert OutfitItem.query.count() == 0

# Tests for checking that the expected behavior of the routes and pages is correct.
def test_save_outfit_route_saves_and_returns_the_new_id(logged_in_client, test_user):
    item_id = make_item(test_user)

    response = logged_in_client.post("/save-outfit", json={
        "name": "Brunch",
        "items": [entry(item_id, x=40, y=80)],
    })

    assert response.status_code == 201
    body = response.get_json()
    assert body["message"] == "Outfit saved successfully!"

    with app.app_context():
        saved = Outfit.query.one()
        assert body["outfit_id"] == saved.id
        assert saved.name == "Brunch"

# A test which is used to make sure that the home page renders the closet items as draggable cards.
def test_home_page_renders_closet_items_as_draggable_cards(logged_in_client, test_user):
    item_id = make_item(test_user, "Black Sweater", "https://example.com/sweater.jpg")

    html = logged_in_client.get("/").get_data(as_text=True)

    assert 'draggable="true"' in html
    assert f'data-item-id="{item_id}"' in html
    assert 'data-item-name="Black Sweater"' in html
    assert 'data-image-src="https://example.com/sweater.jpg"' in html
    assert 'id="outfitCanvas"' in html

# A test which is used to make sure that the saved outfits page list the outfits and its clothing items correctly.
def test_saved_outfits_page_lists_the_outfit_and_its_clothing(logged_in_client, test_user):
    item_id = make_item(test_user, "Denim Jacket", "https://example.com/jacket.jpg")
    with app.app_context():
        services.save_outfit("Weekend Look", [entry(item_id)], test_user)

    html = logged_in_client.get("/saved-outfits").get_data(as_text=True)

    assert "Weekend Look" in html
    assert 'alt="Denim Jacket"' in html
    assert 'src="https://example.com/jacket.jpg"' in html

# Test for making sure that the saved outfits page displays multiple outfits alongside their clothing items correctly.
def test_saved_outfits_page_displays_multiple_outfits(logged_in_client, test_user):
    shirt = make_item(test_user, "White Shirt", "https://example.com/shirt.jpg")
    shoes = make_item(test_user, "Brown Shoes", "https://example.com/shoes.jpg")
    jeans = make_item(test_user, "Blue Jeans", "https://example.com/jeans.jpg")

    with app.app_context():
        services.save_outfit("Office Look", [entry(shirt), entry(jeans)], test_user)
        services.save_outfit("Weekend Look", [entry(shoes)], test_user)

    html = logged_in_client.get("/saved-outfits").get_data(as_text=True)

    assert "Office Look" in html
    assert "Weekend Look" in html
    assert re.search(r"2\s+clothing items", html)
    assert re.search(r"1\s+clothing item", html)
    assert 'alt="White Shirt"' in html
    assert 'alt="Brown Shoes"' in html


# A test which is used to make sure that the resized dimension of an outfit item is saved in the database.
def test_resized_outfit_item_dimensions_are_saved_and_displayed(
    logged_in_client,
    test_user,
):
    item_id = make_item(test_user, "Oversized Sweater")

    home_html = logged_in_client.get("/").get_data(as_text=True)
    assert 'classList.add("resize-handle")' in home_html

    response = logged_in_client.post("/save-outfit", json={
        "name": "Resized Look",
        "items": [{
            "item_id": item_id,
            "position_x": 25,
            "position_y": 40,
            "width": 240,
            "height": 200,
        }],
    })

    assert response.status_code == 201
    with app.app_context():
        saved_item = OutfitItem.query.one()
        assert saved_item.width == 240
        assert saved_item.height == 200

    saved_html = logged_in_client.get("/saved-outfits").get_data(as_text=True)
    assert 'data-width="240.0"' in saved_html
    assert 'data-height="200.0"' in saved_html

# Integration test for a user building an outfit, saving it, and then seeing it on the saved outfits page. There is also a check for positions saved in the database.
def test_full_outfit_workflow(logged_in_client, test_user):
    shirt = make_item(test_user, "White Shirt", "https://example.com/shirt.jpg")
    jeans = make_item(test_user, "Blue Jeans", "https://example.com/jeans.jpg")

    # 1. The closet should show both clothing items as draggable cards on the outfit builder page.
    home_html = logged_in_client.get("/").get_data(as_text=True)
    assert home_html.count('draggable="true"') == 2

    # 2. The user is able to save an outfit with a name alongside the positions they chose.
    response = logged_in_client.post("/save-outfit", json={
        "name": "Date Night",
        "items": [entry(shirt, x=50, y=30), entry(jeans, x=60, y=200)],
    })
    assert response.status_code == 201

    # 3. The outfit appears on the saved outfits page.
    outfits_html = logged_in_client.get("/saved-outfits").get_data(as_text=True)
    assert "Date Night" in outfits_html
    assert 'alt="White Shirt"' in outfits_html
    assert 'alt="Blue Jeans"' in outfits_html

    # 4. The positions should be stored correctly in the database.
    with app.app_context():
        positions = {
            link.item_id: (link.position_x, link.position_y)
            for link in OutfitItem.query.all()
        }
        assert positions == {shirt: (50.0, 30.0), jeans: (60.0, 200.0)}