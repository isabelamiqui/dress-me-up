import os
import json
from io import BytesIO
import requests

from urllib.parse import unquote, urlparse
from supabase import create_client
from google import genai
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db
from models import Item, Outfit, OutfitItem, User

# Name of the Supabase Storage bucket that holds the clothing photos.
BUCKET_NAME = "clothing-images"

# Returns a Supabase client object that can be used to interact with the Supabase API.
def get_supabase():
    return create_client(
        os.environ.get("SUPABASE_URL"),
        os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    )

def remove_background(uploaded_file):
    api_key = os.environ.get("CLIPDROP_API_KEY")

    if not api_key:
        raise ValueError("Clipdrop API key is missing.")

    uploaded_file.seek(0)

    response = requests.post(
        "https://clipdrop-api.co/remove-background/v1",
        headers={
            "x-api-key": api_key
        },
        files={
            "image_file": (
                uploaded_file.filename,
                uploaded_file.read(),
                uploaded_file.mimetype
            )
        },
        timeout=60
    )

    if response.status_code != 200:
        raise ValueError(
            f"Background removal failed: {response.text}"
        )

    # Clipdrop returns the processed image as PNG bytes.
    processed_image = BytesIO(response.content)
    processed_image.filename = "background_removed.png"
    processed_image.mimetype = "image/png"

    return processed_image

# Function to upload an image file to the Supabase Storage Bucket. If the file name already exists,
# a number is appended at the end of the file name.
def upload_image(uploaded_file):
    supabase = get_supabase()

    original_name = uploaded_file.filename
    name, extension = os.path.splitext(original_name)
    image_name = original_name
    counter = 1

    while True:
        try:
            uploaded_file.seek(0)

            supabase.storage.from_(BUCKET_NAME).upload(
                path=image_name,
                file=uploaded_file.read(),
                file_options={
                    "content-type": uploaded_file.mimetype
                }
            )
            break

        except Exception as e:
            if "409" in str(e) or "Duplicate" in str(e):
                image_name = f"{name}_{counter}{extension}"
                counter += 1
            else:
                raise

    return supabase.storage.from_(BUCKET_NAME).get_public_url(image_name)

# Function to add a clothing item that belongs to one user.
def add_item(
    item_name,
    uploaded_file,
    user_id,
    clothing_type,
    color=None,
    pattern=None,
    formality=None,
    season=None
):
    processed_image = remove_background(uploaded_file)
    image_url = upload_image(processed_image)

    new_item = Item(
        item_name=item_name,
        image_name=image_url,
        user_id=user_id,
        clothing_type=clothing_type,
        color=color,
        pattern=pattern,
        formality=formality,
        season=season
    )
    db.session.add(new_item)
    db.session.commit()
    return new_item

# Functions to retrieve only the items that belong to one user and are not in the laundry basket.
def get_all_items(user_id):
    return Item.query.filter_by(user_id=user_id, in_laundry=False).all()

# Function to retrieve only the items that one user moved to the laundry basket.
def get_laundry_items(user_id):
    return Item.query.filter_by(user_id=user_id, in_laundry=True).all()

# Function to move a clothing item into or out of the laundry basket. It only works if the item belongs to the user.
def set_laundry(item_id, user_id, in_laundry):
    item = Item.query.filter_by(id=item_id, user_id=user_id).first()
    if not item:
        raise ValueError("You can only move items from your own closet.")

    item.in_laundry = in_laundry
    db.session.commit()
    return item

# Extracts the storage file path from a Supabase public image URL.
def get_storage_image_path(image_url):
    if not image_url:
        return None

    parsed_url = urlparse(image_url)
    storage_prefix = f"/storage/v1/object/public/{BUCKET_NAME}/"

    if storage_prefix not in parsed_url.path:
        return None

    image_path = parsed_url.path.split(storage_prefix, 1)[1]

    return unquote(image_path) if image_path else None


# Permanently deletes a clothing item belonging to the user.
def delete_item(item_id, user_id):
    item = Item.query.filter_by(id=item_id, user_id=user_id).first()

    if not item:
        raise ValueError("You can only delete items from your own closet.")

    # Save the image path before deleting the database record.
    image_path = get_storage_image_path(item.image_name)

    try:
        # Remove references to this item from saved outfits.
        OutfitItem.query.filter_by(item_id=item.id).delete(
            synchronize_session=False
        )

        # Delete the clothing item itself.
        db.session.delete(item)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # Attempt to remove the image from Supabase Storage.
    # A storage failure should not undo the database deletion.
    if image_path:
        try:
            supabase = get_supabase()
            supabase.storage.from_(BUCKET_NAME).remove([image_path])
            return True
        except Exception:
            return False

    return False


# Permanently deletes a saved outfit belonging to the user.
def delete_outfit(outfit_id, user_id):
    outfit = Outfit.query.filter_by(
        id=outfit_id,
        user_id=user_id
    ).first()

    if not outfit:
        raise ValueError("You can only delete your own saved outfits.")

    try:
        # Remove the outfit's clothing-item references first.
        OutfitItem.query.filter_by(outfit_id=outfit.id).delete(
            synchronize_session=False
        )

        # Delete the saved outfit.
        db.session.delete(outfit)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return True

# Function to save an outfit and its clothing items to the database.
def save_outfit(outfit_name, outfit_items, user_id):
    new_outfit = Outfit(name=outfit_name, user_id=user_id)

    db.session.add(new_outfit)
    db.session.flush()

    for item in outfit_items:
        owned_item = Item.query.filter_by(id=item["item_id"], user_id=user_id).first()
        if not owned_item:
            raise ValueError("You can only use items from your own closet.")

        outfit_item = OutfitItem(
            outfit_id=new_outfit.id,
            item_id=item["item_id"],
            position_x=item["position_x"],
            position_y=item["position_y"],
            width=item.get("width", 160),
            height=item.get("height", 160)
        )

        db.session.add(outfit_item)

    db.session.commit()

    return new_outfit

# Function to retrieve only the outfits that belong to one user.
def get_all_outfits(user_id):
    return Outfit.query.filter_by(user_id=user_id).order_by(Outfit.created_at.desc()).all()

def register_user(email, name, password):
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        raise ValueError("This email is already in use")

    new_user = User(
        email=email,
        name=name,
        password_hash=generate_password_hash(password)
    )
    db.session.add(new_user)
    db.session.commit()

    return new_user

# Function to check an email and password. Returns the user if they are correct.
def authenticate_user(email, password):
    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        raise ValueError("Invalid email or password")

    return user

# Turns one user's closet into text that the AI stylist can read.
def describe_closet(user_id):
    items = get_all_items(user_id)

    if not items:
        return "The user has no clothing items yet."

    lines = []
    for item in items:
        line = (
            f"- {item.item_name} (id {item.id}): "
            f"type={item.clothing_type}, color={item.color}, pattern={item.pattern}, "
            f"formality={item.formality}, season={item.season}"
        )
        lines.append(line)

    return "\n".join(lines)


# Sends the user's message and their closet to Gemini and returns the stylist's answer.
def ask_stylist(user_id, user_message):
    closet = describe_closet(user_id)

    prompt = f"""You are a friendly personal stylist inside the Dress Me Up app.
Only suggest outfits using the clothing items listed below.
Use each item's categories (type, color, pattern, formality, season) to match the user's request.
If the closet does not have what the user needs, say so honestly.
Keep your answer short and do not use markdown formatting like ** or #.
Answer in JSON with two fields:
"reply": your short answer for the user,
"item_ids": a list with the id numbers of the items you suggested (use [] if you did not suggest an outfit).

User's closet:
{closet}

User's message:
{user_message}"""

    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )
    result = json.loads(response.text)

    # Only keeps the ids of items that are really in this user's closet.
    closet_ids = [item.id for item in get_all_items(user_id)]
    item_ids = [item_id for item_id in result.get("item_ids", []) if item_id in closet_ids]

    return result.get("reply", ""), item_ids

   