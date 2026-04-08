from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, default=0)
    room = db.Column(db.String(50), default='Workshop')
    location = db.Column(db.String(100), nullable=False)
    
    # Optional fields
    manufacturer = db.Column(db.String(100), nullable=True)
    package_type = db.Column(db.String(50), nullable=True)
    datasheet_url = db.Column(db.String(255), nullable=True)
    
    # Flexible field
    specs_notes = db.Column(db.Text, nullable=True)
    
    # Image
    image_filename = db.Column(db.String(100), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Item {self.name}>'
