from flask import Flask

from config import Config
from extensions import db, login_manager
from models import User, Item, Outfit, OutfitItem
from routes import register_routes

# Used to initialize the Flask application.
app = Flask(__name__)
app.config.from_object(Config)

# Connect the database to the app, then attach the routes.
db.init_app(app)
login_manager.init_app(app)

# Used by Flask-Login to find the logged-in user from the session.
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
register_routes(app)

# Used to create the table if it does not exist.
with app.app_context():
    db.create_all()

# Runs the app if executed.
if __name__ == "__main__":
    app.run(debug=True)