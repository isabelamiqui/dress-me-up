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
import services

# Unit test for checking that a categorized item is saved to the database.
def add_categorized_item(user_id, **categories):
    with (
        patch("services.remove_background", side_effect=lambda image: image),
        patch("services.upload_image", return_value="https://example.com/item.jpg"),
    ):
        return services.add_item(
            "Test Clothing",
            BytesIO(b"fake image content"),
            user_id,
            categories.get("clothing_type"),
            categories.get("color"),
            categories.get("pattern"),
            categories.get("formality"),
            categories.get("season"),
        )

# Unit test for checking that each category is saved correctly when adding a categorized item.
def test_add_item_saves_clothing_type(test_user):
    with app.app_context():
        item = add_categorized_item(test_user, clothing_type="Tops")
        assert item.clothing_type == "Tops"

# Unit test for checking that colors are saved correctly when adding a categorized item.
def test_add_item_saves_color(test_user):
    with app.app_context():
        item = add_categorized_item(test_user, color="Blue")
        assert item.color == "Blue"

# Unit test for checking that patterns are saved correctly when adding a categorized item.
def test_add_item_saves_pattern(test_user):
    with app.app_context():
        item = add_categorized_item(test_user, pattern="Striped")
        assert item.pattern == "Striped"

# Unit test for checking that formality is saved correctly when adding a categorized item.
def test_add_item_saves_formality(test_user):
    with app.app_context():
        item = add_categorized_item(test_user, formality="Business Casual")
        assert item.formality == "Business Casual"

# Unit test for checking that seasons are saved correctly when adding a categorized item.
def test_add_item_saves_season(test_user):
    with app.app_context():
        item = add_categorized_item(test_user, season="Winter")
        assert item.season == "Winter"

# Integration test for checking that all category values are saved together when adding a categorized item.
def test_add_item_keeps_all_category_values_together(test_user):
    with app.app_context():
        item = add_categorized_item(
            test_user,
            clothing_type="Outerwear",
            color="Black",
            pattern="Plaid",
            formality="Casual",
            season="Fall",
        )

        saved_item = db.session.get(Item, item.id)
        assert (
            saved_item.clothing_type,
            saved_item.color,
            saved_item.pattern,
            saved_item.formality,
            saved_item.season,
        ) == ("Outerwear", "Black", "Plaid", "Casual", "Fall")

# Test to make sure that the describe closet function returns a message if the closet is empty.
def test_describe_closet_returns_message_when_empty(test_user):
    with app.app_context():
        assert services.describe_closet(test_user) == "The user has no clothing items yet."

# A test which is used to make sure the describe closet function returns a description that includes all item categories.
def test_describe_closet_includes_all_item_categories(test_user):
    with app.app_context():
        item = Item(
            item_name="Floral Dress",
            image_name="https://example.com/dress.jpg",
            user_id=test_user,
            clothing_type="Dresses",
            color="Blue",
            pattern="Floral",
            formality="Semi-Formal",
            season="Spring",
        )
        db.session.add(item)
        db.session.commit()

        description = services.describe_closet(test_user)

        assert f"Floral Dress (id {item.id})" in description
        assert "type=Dresses, color=Blue, pattern=Floral" in description
        assert "formality=Semi-Formal, season=Spring" in description

# A test which is used to make sure that the describe closet function only includes items from the requested user and not nonrelated users.
def test_describe_closet_only_includes_requested_users_items(test_user):
    with app.app_context():
        other_user = User(
            email="stylist-other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(other_user)
        db.session.flush()
        db.session.add(Item(
            item_name="My Jacket",
            image_name="https://example.com/my-jacket.jpg",
            user_id=test_user,
        ))
        db.session.add(Item(
            item_name="Private Coat",
            image_name="https://example.com/private-coat.jpg",
            user_id=other_user.id,
        ))
        db.session.commit()

        description = services.describe_closet(test_user)

        assert "My Jacket" in description
        assert "Private Coat" not in description

# A test which is used to make sure that the ask stylist function includes the user's message and closet description within the prompt sent to Gemini.
def test_ask_stylist_includes_message_and_closet_in_prompt(test_user):
    with app.app_context():
        db.session.add(Item(
            item_name="Black Sweater",
            image_name="https://example.com/sweater.jpg",
            user_id=test_user,
            clothing_type="Tops",
            color="Black",
            pattern="Solid",
            formality="Casual",
            season="Winter",
        ))
        db.session.commit()

        with patch("services.genai.Client") as mock_client_factory:
            mock_client = mock_client_factory.return_value
            mock_client.models.generate_content.return_value.text = '{"reply": "Try the sweater.", "item_ids": []}'

            response = services.ask_stylist(test_user, "I need a warm casual look.")

        prompt = mock_client.models.generate_content.call_args.kwargs["contents"]
        assert "I need a warm casual look." in prompt
        assert "Black Sweater" in prompt
        assert "color=Black" in prompt
        assert response == ("Try the sweater.", [])

# A test which is used to make sure that the ask stylist function uses the Gemini API key configured within the environment variables.
def test_ask_stylist_uses_configured_gemini_api_key(test_user, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    with app.app_context(), patch("services.genai.Client") as mock_client_factory:
        mock_client_factory.return_value.models.generate_content.return_value.text = '{"reply": "Suggestion.", "item_ids": []}'

        services.ask_stylist(test_user, "Suggest something.")

        mock_client_factory.assert_called_once_with(api_key="test-gemini-key")

# A test which is used to make sure that the ask stylist function uses the correct Gemini model when generating content.
def test_ask_stylist_uses_expected_gemini_model(test_user):
    with app.app_context(), patch("services.genai.Client") as mock_client_factory:
        mock_client_factory.return_value.models.generate_content.return_value.text = '{"reply": "Suggestion.", "item_ids": []}'

        services.ask_stylist(test_user, "Suggest something.")

        call = mock_client_factory.return_value.models.generate_content.call_args
        assert call.kwargs["model"] == "gemini-3.5-flash"

# An integration test which is used to make sure that the stylist page submits a message and displays the reply from Gemini.
def test_stylist_page_submits_message_and_displays_reply(logged_in_client, test_user):
    with patch("services.ask_stylist", return_value=("Try a cozy sweater.", [])) as mock_ask:
        response = logged_in_client.post(
            "/stylist",
            data={"message": "  What should I wear?  "},
        )

    assert response.status_code == 200
    assert b"What should I wear?" in response.data
    assert b"Try a cozy sweater." in response.data
    mock_ask.assert_called_once_with(test_user, "What should I wear?")


# Tests used for login, registration, and authentication.
def test_registration_creates_a_user(client):
    response = client.post("/register", data={
        "name": "New User",
        "email": "new@example.com",
        "password": "Password123!",
        "confirm_password": "Password123!",
    })

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    with app.app_context():
        user = User.query.filter_by(email="new@example.com").first()
        assert user is not None
        assert user.name == "New User"
        assert user.password_hash != "Password123!"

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

# Unit test for checking that a valid email format is accepted during registration.
def test_registration_accepts_valid_email_format(client):
    response = client.post("/register", data={
        "name": "Valid Email User",
        "email": "  Valid.User@Example.COM  ",
        "password": "Password123!",
        "confirm_password": "Password123!",
    })

    assert response.status_code == 302
    with app.app_context():
        user = User.query.filter_by(email="valid.user@example.com").one()
        assert user.name == "Valid Email User"

# Unit test to check that an email gets rejected if it doesn't have a domain suffix.
def test_registration_rejects_email_without_domain_suffix(client):
    response = client.post("/register", data={
        "name": "Invalid Email",
        "email": "student@example",
        "password": "password123",
        "confirm_password": "password123",
    })

    assert response.status_code == 200
    assert b"Please enter a valid email" in response.data

# Unit test for checking that a password has exactly eight characters to meet the minimum length requirement.
def test_registration_accepts_password_at_minimum_length(client):
    response = client.post("/register", data={
        "name": "Eight Char",
        "email": "eight@example.com",
        "password": "Abcdef1!",
        "confirm_password": "Abcdef1!",
    })

    assert response.status_code == 302
    with app.app_context():
        assert User.query.filter_by(email="eight@example.com").count() == 1

# Unit test for checking that a password below the minimum length is rejected during registration.
def test_registration_rejects_password_below_minimum_length(client):
    response = client.post("/register", data={
        "name": "Short Password",
        "email": "short@example.com",
        "password": "1234567",
        "confirm_password": "1234567",
    })

    assert response.status_code == 200
    assert b"Password must be at least 8 characters" in response.data
    with app.app_context():
        assert User.query.filter_by(email="short@example.com").first() is None

# Unit test for checking that mismatched passwords are rejected during registration.
def test_registration_rejects_mismatched_passwords(client):
    response = client.post("/register", data={
        "name": "Mismatch",
        "email": "mismatch@example.com",
        "password": "Password123!",
        "confirm_password": "Password456!",
    })

    assert response.status_code == 200
    assert b"Passwords do not match" in response.data
    with app.app_context():
        assert User.query.filter_by(email="mismatch@example.com").first() is None

# Unit test for checking that duplicate emails are rejected during registration.
def test_registration_rejects_duplicate_email(client):
    registration = {
        "name": "Duplicate",
        "email": "duplicate@example.com",
        "password": "Password123!",
        "confirm_password": "Password123!",
    }
    assert client.post("/register", data=registration).status_code == 302

    response = client.post("/register", data=registration)

    assert response.status_code == 200
    assert b"This email is already in use" in response.data

# Unit test for checking that a password without an uppercase letter is rejected during registration.
def test_registration_rejects_password_without_uppercase(client):
    response = client.post("/register", data={
        "name": "No Upper",
        "email": "noupper@example.com",
        "password": "password1!",
        "confirm_password": "password1!",
    })

    assert response.status_code == 200
    assert b"uppercase letter" in response.data

# Unit test for checking that a password without a number is rejected during registration.
def test_registration_rejects_password_without_number(client):
    response = client.post("/register", data={
        "name": "No Number",
        "email": "nonumber@example.com",
        "password": "Password!",
        "confirm_password": "Password!",
    })

    assert response.status_code == 200
    assert b"at least one number" in response.data

# Unit test for checking that a password without a special character is rejected during registration.
def test_registration_rejects_password_without_special_character(client):
    response = client.post("/register", data={
        "name": "No Special",
        "email": "nospecial@example.com",
        "password": "Password1",
        "confirm_password": "Password1",
    })

    assert response.status_code == 200
    assert b"special character" in response.data 

# Tests used for making sure that the login page only accepts valid credentials.
def test_login_accepts_valid_credentials(client, test_user):
    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "password123",
    })

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert client.get("/").status_code == 200

# A unit test which is used for checking that invalid credentials are rejected during login.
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

# A test for making sure a user is logged in before they can access the laundry page.
def test_unauthenticated_user_cannot_access_laundry(client):
    response = client.get("/laundry")

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/login?next=")

# A test which is used for making sure that the laundry page only shows items that are supposed to be in the laundry basket.
def test_laundry_page_shows_only_laundry_items(logged_in_client, test_user):
    with app.app_context():
        db.session.add_all([
            Item(
                item_name="Clean Shirt",
                image_name="https://example.com/clean-shirt.jpg",
                user_id=test_user,
                in_laundry=False,
            ),
            Item(
                item_name="Laundry Jeans",
                image_name="https://example.com/laundry-jeans.jpg",
                user_id=test_user,
                in_laundry=True,
            ),
        ])
        db.session.commit()

    response = logged_in_client.get("/laundry")

    assert response.status_code == 200
    assert b"Laundry Jeans" in response.data
    assert b"Clean Shirt" not in response.data

# A test used to make sure that the get laundry items function only returns items that belong to a user and are supposed to be in the laundry basket.
def test_get_laundry_items_returns_only_the_users_laundry_items(test_user):
    with app.app_context():
        other_user = User(
            email="laundry-query-other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(other_user)
        db.session.flush()
        db.session.add_all([
            Item(
                item_name="My Laundry Item",
                image_name="https://example.com/my-laundry-item.jpg",
                user_id=test_user,
                in_laundry=True,
            ),
            Item(
                item_name="My Closet Item",
                image_name="https://example.com/my-closet-item.jpg",
                user_id=test_user,
                in_laundry=False,
            ),
            Item(
                item_name="Other User Laundry Item",
                image_name="https://example.com/other-laundry-item.jpg",
                user_id=other_user.id,
                in_laundry=True,
            ),
        ])
        db.session.commit()

        items = services.get_laundry_items(test_user)

        assert [item.item_name for item in items] == ["My Laundry Item"]

# A test used to make sure that the set laundry function does not accept an item that is not owned by the user.
def test_set_laundry_rejects_an_item_not_owned_by_the_user(test_user):
    with app.app_context():
        other_user = User(
            email="laundry-owner-other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(other_user)
        db.session.flush()
        foreign_item = Item(
            item_name="Private Laundry Item",
            image_name="https://example.com/private-laundry-item.jpg",
            user_id=other_user.id,
            in_laundry=False,
        )
        db.session.add(foreign_item)
        db.session.commit()
        foreign_item_id = foreign_item.id

        with pytest.raises(ValueError, match="only move items from your own closet"):
            services.set_laundry(foreign_item_id, test_user, True)

        assert db.session.get(Item, foreign_item_id).in_laundry is False

# A test which is used for making sure that a user can move an item into and out of their laundry basket.
def test_laundry_routes_move_an_item_out_and_back(logged_in_client, test_user):
    with app.app_context():
        item = Item(
            item_name="Blue Shirt",
            image_name="https://example.com/blue-shirt.jpg",
            user_id=test_user,
        )
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    add_response = logged_in_client.post(f"/laundry/add/{item_id}")
    assert add_response.status_code == 302
    with app.app_context():
        assert db.session.get(Item, item_id).in_laundry is True

    remove_response = logged_in_client.post(f"/laundry/remove/{item_id}")
    assert remove_response.status_code == 302
    with app.app_context():
        assert db.session.get(Item, item_id).in_laundry is False

# A test which is used for making sure that a user cannot move another user's items from their laundry basket.
def test_user_cannot_move_another_users_items_to_or_from_laundry(
    logged_in_client,
    test_user,
):
    with app.app_context():
        other_user = User(
            email="laundry-other@example.com",
            name="Other User",
            password_hash="already-hashed",
        )
        db.session.add(other_user)
        db.session.flush()

        closet_item = Item(
            item_name="Other User's Shirt",
            image_name="https://example.com/other-shirt.jpg",
            user_id=other_user.id,
            in_laundry=False,
        )
        laundry_item = Item(
            item_name="Other User's Jeans",
            image_name="https://example.com/other-jeans.jpg",
            user_id=other_user.id,
            in_laundry=True,
        )
        db.session.add_all([closet_item, laundry_item])
        db.session.commit()
        closet_item_id = closet_item.id
        laundry_item_id = laundry_item.id

    logged_in_client.post(f"/laundry/add/{closet_item_id}")
    logged_in_client.post(f"/laundry/remove/{laundry_item_id}")

    with app.app_context():
        assert db.session.get(Item, closet_item_id).in_laundry is False
        assert db.session.get(Item, laundry_item_id).in_laundry is True

# An integration test for moving an item between the closet and laundry pages.
def test_laundry_workflow_updates_closet_and_basket_pages(logged_in_client, test_user):
    with app.app_context():
        item = Item(
            item_name="Green Coat",
            image_name="https://example.com/green-coat.jpg",
            user_id=test_user,
        )
        db.session.add(item)
        db.session.commit()
        item_id = item.id

    assert b"Green Coat" in logged_in_client.get("/").data
    assert b"Green Coat" not in logged_in_client.get("/laundry").data

    add_response = logged_in_client.post(f"/laundry/add/{item_id}")
    assert add_response.status_code == 302
    assert b"Green Coat" not in logged_in_client.get("/").data
    assert b"Green Coat" in logged_in_client.get("/laundry").data

    remove_response = logged_in_client.post(f"/laundry/remove/{item_id}")
    assert remove_response.status_code == 302
    assert b"Green Coat" in logged_in_client.get("/").data
    assert b"Green Coat" not in logged_in_client.get("/laundry").data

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

# A test which is used to make sure that the home page loads correctly.
def test_home_page_loads(logged_in_client):
    response = logged_in_client.get("/")
    assert response.status_code == 200

# A test for making sure that the about page loads correctly.
def test_about_page_loads():
    client = app.test_client()
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About Dress Me Up" in response.data

# A test for making sure that the navigation links and logout button are present on all pages for logged-in users.
def test_navigation_links_and_logout_render_on_all_pages(logged_in_client):
    expected_links = {
        "/": ["/", "/saved-outfits", "/stylist", "/laundry", "/about", "/logout"],
        "/about": ["/", "/saved-outfits", "/stylist", "/laundry", "/about", "/logout"],
        "/saved-outfits": ["/", "/saved-outfits", "/stylist", "/laundry", "/about", "/logout"],
        "/stylist": ["/", "/saved-outfits", "/stylist", "/laundry", "/about", "/logout"],
        "/laundry": ["/", "/saved-outfits", "/stylist", "/laundry", "/about", "/logout"],
    }

    for path, links in expected_links.items():
        response = logged_in_client.get(path)
        assert response.status_code == 200
        for link in links:
            assert f'href="{link}"'.encode() in response.data

# A test which is used for making sure that that the closet shows a message when empty.
def test_empty_closet_shows_message(logged_in_client):
    with app.app_context():
        Item.query.delete()
        db.session.commit()
    response = logged_in_client.get("/")
    assert response.status_code == 200
    assert b"Your closet is waiting" in response.data

# A tests to make sure an item without a photo is not saved to the database.
def test_item_without_photo_is_not_saved(logged_in_client):
    response = logged_in_client.post("/", data={"itemName": "Shirt Without Photo"}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert Item.query.filter_by(item_name="Shirt Without Photo").first() is None

# A test which is used to make sure that an item with a photo is saved to the database.
def test_item_with_photo_is_saved(logged_in_client, test_user):
    data = {
        "itemName": "Blue Shirt",
        "imageFile": (BytesIO(b"fake image content"), "test_shirt.jpg"),
    }

    processed_image = BytesIO(b"processed image content")
    processed_image.filename = "test_shirt.png"
    processed_image.mimetype = "image/png"

    with (
        patch("services.remove_background", return_value=processed_image),
        patch("services.get_supabase") as mock_get_supabase,
    ):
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