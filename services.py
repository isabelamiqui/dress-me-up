import os

from supabase import create_client

from extensions import db
from models import Item

# Name of the Supabase Storage bucket that holds the clothing photos.
BUCKET_NAME = "clothing-images"

# Returns a Supabase client object that can be used to interact with the Supabase API.
def get_supabase():
    return create_client(
        os.environ.get("SUPABASE_URL"),
        os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    )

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

# Functions to add and retrieve items from the database.
def add_item(item_name, uploaded_file):
    image_url = upload_image(uploaded_file)

    new_item = Item(item_name=item_name, image_name=image_url)
    db.session.add(new_item)
    db.session.commit()

    return new_item

# Function to retrieve all items from the database.
def get_all_items():
    return Item.query.all()