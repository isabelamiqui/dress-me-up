import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Used to initialize the Flask application
app = Flask(__name__)

# Although we are using sqlite for now, we plan to use MySQL when Railway hosts the application.
# For now, the database does not require a server, a database will be created automatically
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DATABASE_URL", "sqlite:///wardrobe.db")
db = SQLAlchemy(app)

# Folder where database items will be stored
upload_folder= 'static/uploads'
os.makedirs(upload_folder, exist_ok=True)

# A class which represents a clothing item within the database table
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    image_name = db.Column(db.String(100), nullable=False)

# Used to create the database file alongside the table whenever the app first runs
with app.app_context():
    db.create_all()

# Helps define the route for the homepage
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        item_name = request.form.get("itemName")
        uploaded_file = request.files.get("imageFile")

        if item_name and uploaded_file and uploaded_file.filename != "":
            # Used to save the photo into the uploads folder
            uploaded_file.save(upload_folder + "/" + uploaded_file.filename)

            # Used to save item information to the database
            new_item = Item(item_name=item_name, image_name=uploaded_file.filename)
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