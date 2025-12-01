from flask import request, jsonify
from flask_restful import Resource
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from models import User
from extensions import db
from utils import validate_username, validate_password_strength, validate_vehicle_number

class UserRegister(Resource):
    """
    API Resource for User Registration.
    """
    def post(self):
        data = request.get_json()
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        vehicle_number = data.get('vehicle_number')

        # --- Validation ---
        if not validate_username(username):
            return {"msg": "Invalid username format (alphanumeric, 3-20 chars)"}, 400
        
        if not email or '@' not in email:
             return {"msg": "Invalid email address"}, 400
        
        if not validate_password_strength(password):
             return {"msg": "Password too weak (min 6 chars)"}, 400

        if not validate_vehicle_number(vehicle_number):
             return {"msg": "Invalid vehicle number format"}, 400

        # Check if user already exists
        if User.query.filter((User.username == username) | (User.email == email)).first():
            return {"msg": "Username or Email already exists"}, 409

        # --- Creation ---
        # Hash the password for security
        hashed_password = generate_password_hash(password)
        
        new_user = User(
            username=username,
            email=email,
            password=hashed_password,
            role='user', # Default role is always 'user' for public registration
            vehicle_number=vehicle_number
        )

        try:
            db.session.add(new_user)
            db.session.commit()
            return {"msg": "User registered successfully"}, 201
        except Exception as e:
            db.session.rollback()
            return {"msg": "Database error occurred", "error": str(e)}, 500

class UserLogin(Resource):
    """
    API Resource for User Login.
    Returns a JWT Access Token upon successful authentication.
    """
    def post(self):
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return {"msg": "Missing username or password"}, 400

        # --- Verification ---
        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password, password):
            return {"msg": "Bad username or password"}, 401

        # --- Token Creation ---
        # We embed the 'role' in the token so the frontend knows permissions
        # and the backend can easily enforce RBAC via the @admin_required decorator
        additional_claims = {"role": user.role}
        
        # FIX: Cast user.id to string because 'identity' must be a string in newer JWT versions
        access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)

        return {
            "access_token": access_token,
            "user_id": user.id,
            "username": user.username,
            "role": user.role
        }, 200