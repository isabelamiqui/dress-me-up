
import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

# Used to initialize the Flask application
app = Flask(__name__)

# Connect to the Supabase database
# We have an sqlite database to have a database for the tests
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DATABASE_URL", "sqlite:///wardrobe.db")
db = SQLAlchemy(app)

# Connect to Supabase Storage
supabase = create_client(
    os.environ.get("SUPABASE_URL"),
    os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
)

# Name of the storage bucket
upload_folder = "clothing-images"

# A class which represents a clothing item within the database table
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    image_name = db.Column(db.String(500), nullable=False)

# Used to create the table if it does not exist
with app.app_context():
    db.create_all()

# Helps define the route for the homepage
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        item_name = request.form.get("itemName")
        uploaded_file = request.files.get("imageFile")

        if item_name and uploaded_file and uploaded_file.filename != "":
            # Upload the photo to Supabase Storage
            original_name = uploaded_file.filename
            name, extension = os.path.splitext(original_name)
            image_name = original_name
            counter = 1

            while True:
                try:
                    uploaded_file.seek(0)

                    supabase.storage.from_(upload_folder).upload(
                        path=image_name,
                        file=uploaded_file.read(),
                        file_options={
                            "content-type": uploaded_file.mimetype
                        }
                    )
                    break

                except Exception as e:
                    # Try another filename if the file already exists
                    if "409" in str(e) or "Duplicate" in str(e):
                        image_name = f"{name}_{counter}{extension}"
                        counter += 1
                    else:
                        raise

            # Used to save item information to the database
            image_url = supabase.storage.from_(upload_folder).get_public_url(
                image_name
            )
            new_item = Item(item_name=item_name, image_name=image_url)
            db.session.add(new_item)
            db.session.commit()

        return redirect(url_for("home"))

    # Used to display every clothing item from the database
    clothes = Item.query.all()
    return render_template("home.html", clothes=clothes)

# Used to render the about HTML web page
@app.route("/about")
def about():
    return render_template("about.html")

# Runs the app if executed
if __name__ == "__main__":
    app.run(debug=True)