from flask import Flask

from config import Config
from extensions import db
from models import Item, Outfit, OutfitItem
from routes import register_routes

# Used to initialize the Flask application.
app = Flask(__name__)
app.config.from_object(Config)

# Connect the database to the app, then attach the routes.
db.init_app(app)
register_routes(app)

# Used to create the table if it does not exist.
with app.app_context():
    db.create_all()

# Runs the app if executed.
if __name__ == "__main__":
    app.run(debug=True)