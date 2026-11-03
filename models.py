from extensions import db

# A class which represents a clothing item within the database table.
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    image_name = db.Column(db.String(500), nullable=False)