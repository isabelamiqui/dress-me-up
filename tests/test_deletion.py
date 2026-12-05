from unittest.mock import Mock

import pytest

import services
from app import app, db
from models import Item, Outfit, OutfitItem, User

pytestmark = pytest.mark.filterwarnings(
    "ignore:datetime\\.datetime\\.utcnow\\(\\) is deprecated:DeprecationWarning:sqlalchemy\\.sql\\.schema"
)

# A function for creating an item in the database for testing purposes.
def make_item(user_id, image_url="https://example.com/shirt.jpg"):
    with app.app_context():
        item = Item(
            item_name="Test Shirt",
            image_name=image_url,
            user_id=user_id,
        )
        db.session.add(item)
        db.session.commit()
        return item.id

# A function for creating another user in the database for testing purposes.
def make_other_user():
    with app.app_context():
        user = User(
            email="other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(user)
        db.session.commit()
        return user.id

# A test to ensure that deleting an item removes it from the database, but doesn't delete the outfit itself.
def test_delete_item_removes_item_and_outfit_references(test_user):
    item_id = make_item(test_user)
    with app.app_context():
        outfit = Outfit(name="Weekend", user_id=test_user)
        db.session.add(outfit)
        db.session.flush()
        db.session.add(OutfitItem(
            outfit_id=outfit.id,
            item_id=item_id,
            position_x=10,
            position_y=20,
        ))
        outfit_id = outfit.id
        db.session.commit()

        assert services.delete_item(item_id, test_user) is False

        assert db.session.get(Item, item_id) is None
        assert OutfitItem.query.filter_by(item_id=item_id).count() == 0
        assert db.session.get(Outfit, outfit_id) is not None

# A test to ensure that deleting an item removes its image from the Supabase storage.
def test_delete_item_removes_image_from_supabase_storage(test_user, monkeypatch):
    image_url = (
        "https://project.supabase.co/storage/v1/object/public/"
        "clothing-images/folder/blue%20shirt.jpg"
    )
    item_id = make_item(test_user, image_url)
    supabase = Mock()
    monkeypatch.setattr(services, "get_supabase", lambda: supabase)

    with app.app_context():
        assert services.delete_item(item_id, test_user) is True
        assert db.session.get(Item, item_id) is None

    supabase.storage.from_.assert_called_once_with("clothing-images")
    supabase.storage.from_.return_value.remove.assert_called_once_with(
        ["folder/blue shirt.jpg"]
    )

# A test to ensure that if the Supabase storage fails, the item is still deleted from the database.
def test_delete_item_keeps_database_deletion_when_storage_fails(
    test_user,
    monkeypatch,
):
    image_url = (
        "https://project.supabase.co/storage/v1/object/public/"
        "clothing-images/shirt.jpg"
    )
    item_id = make_item(test_user, image_url)
    supabase = Mock()
    supabase.storage.from_.return_value.remove.side_effect = RuntimeError(
        "Storage unavailable"
    )
    monkeypatch.setattr(services, "get_supabase", lambda: supabase)

    with app.app_context():
        assert services.delete_item(item_id, test_user) is False
        assert db.session.get(Item, item_id) is None

# A test to ensure that a user cannot delete another user's item.
def test_delete_item_rejects_another_users_item(test_user):
    other_user_id = make_other_user()
    item_id = make_item(other_user_id)

    with app.app_context():
        with pytest.raises(
            ValueError,
            match="You can only delete items from your own closet.",
        ):
            services.delete_item(item_id, test_user)

        assert db.session.get(Item, item_id) is not None

# A test to ensure that deleting an outfit does not delete the items associated with it.
def test_delete_outfit_removes_outfit_and_references_but_keeps_items(test_user):
    item_id = make_item(test_user)
    with app.app_context():
        outfit = Outfit(name="Weekend", user_id=test_user)
        db.session.add(outfit)
        db.session.flush()
        db.session.add(OutfitItem(
            outfit_id=outfit.id,
            item_id=item_id,
            position_x=10,
            position_y=20,
        ))
        outfit_id = outfit.id
        db.session.commit()

        assert services.delete_outfit(outfit_id, test_user) is True

        assert db.session.get(Outfit, outfit_id) is None
        assert OutfitItem.query.filter_by(outfit_id=outfit_id).count() == 0
        assert db.session.get(Item, item_id) is not None

# A test to ensure that a user cannot delete another user's outfit.
def test_delete_outfit_rejects_another_users_outfit(test_user):
    other_user_id = make_other_user()
    with app.app_context():
        outfit = Outfit(name="Private Look", user_id=other_user_id)
        db.session.add(outfit)
        db.session.commit()
        outfit_id = outfit.id

        with pytest.raises(
            ValueError,
            match="You can only delete your own saved outfits.",
        ):
            services.delete_outfit(outfit_id, test_user)

        assert db.session.get(Outfit, outfit_id) is not None

# An integration test to ensure that the delete routes remove items and outfits from the database.
def test_delete_routes_remove_items_and_outfits_and_redirect(
    logged_in_client,
    test_user,
):
    item_id = make_item(test_user)
    with app.app_context():
        outfit = services.save_outfit(
            "Integration Look",
            [{"item_id": item_id, "position_x": 10, "position_y": 20}],
            test_user,
        )
        outfit_id = outfit.id

    item_response = logged_in_client.post(f"/item/delete/{item_id}")

    assert item_response.status_code == 302
    assert item_response.headers["Location"].endswith("/")
    with app.app_context():
        assert db.session.get(Item, item_id) is None
        assert OutfitItem.query.filter_by(item_id=item_id).count() == 0

    outfit_response = logged_in_client.post(f"/outfit/delete/{outfit_id}")

    assert outfit_response.status_code == 302
    assert outfit_response.headers["Location"].endswith("/saved-outfits")
    with app.app_context():
        assert db.session.get(Outfit, outfit_id) is None
        assert OutfitItem.query.filter_by(outfit_id=outfit_id).count() == 0