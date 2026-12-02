from extensions import db
from datetime import datetime
from flask_login import UserMixin

# A class which represents a user account.
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

# A class which represents a clothing item within the database table.
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    image_name = db.Column(db.String(500), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    
    clothing_type = db.Column(db.String(50), nullable=True)
    color = db.Column(db.String(50), nullable=True)
    pattern = db.Column(db.String(50), nullable=True)
    formality = db.Column(db.String(50), nullable=True)
    season = db.Column(db.String(50), nullable=True)

    outfit_links = db.relationship(
        "OutfitItem",
        back_populates="clothing_item",
        cascade="all, delete-orphan"
    )

class Outfit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    
    items = db.relationship(
        "OutfitItem",
        backref="outfit",
        cascade="all, delete-orphan"
    )

class OutfitItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    outfit_id = db.Column(db.Integer, db.ForeignKey("outfit.id"), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=False)
    position_x = db.Column(db.Float, nullable=False)
    position_y = db.Column(db.Float, nullable=False)
    width = db.Column(db.Float, nullable=False, default=160)
    height = db.Column(db.Float, nullable=False, default=160)

    clothing_item = db.relationship(
    "Item",
    back_populates="outfit_links"
    )