from extensions import db
from datetime import datetime

# ----------------------------------------------------------------
# User Model
# ----------------------------------------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False) # Should be hashed
    role = db.Column(db.String(10), default='user') # 'admin' or 'user'
    vehicle_number = db.Column(db.String(20), nullable=True)
    
    # Relationships
    reservations = db.relationship('Reservation', backref='user', lazy=True)

# ----------------------------------------------------------------
# Parking Lot Model
# ----------------------------------------------------------------
class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    pin_code = db.Column(db.String(10), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    max_spots = db.Column(db.Integer, nullable=False)

    # Relationships
    spots = db.relationship('ParkingSpot', backref='lot', lazy=True, cascade="all, delete-orphan")

# ----------------------------------------------------------------
# Parking Spot Model
# ----------------------------------------------------------------
class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    status = db.Column(db.String(1), default='A') # 'A' = Available, 'O' = Occupied

# ----------------------------------------------------------------
# Reservation Model
# ----------------------------------------------------------------
class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    time_in = db.Column(db.DateTime, default=datetime.now())
    time_out = db.Column(db.DateTime, nullable=True)
    cost = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), default='Active') # Active, Completed