from flask_jwt_extended import verify_jwt_in_request, get_jwt
from functools import wraps
from flask import jsonify
import re

# ----------------------------------------------------------------
# Admin Required Decorator
# ----------------------------------------------------------------
def admin_required():
    """
    A custom decorator to verify that the user making the request
    has the 'admin' role in their JWT claims.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            # First, verify that a valid JWT is present in the request
            verify_jwt_in_request()
            
            # Get the claims stored in the token
            claims = get_jwt()
            
            # Check if the 'role' claim is 'admin'
            if claims.get("role") == "admin":
                return fn(*args, **kwargs)
            else:
                # Return 403 Forbidden if not an admin
                return jsonify(msg="Admins only!"), 403
        return decorator
    return wrapper

# ----------------------------------------------------------------
# Input Validation Helpers
# ----------------------------------------------------------------

def validate_username(username):
    """
    Checks if the username is valid (alphanumeric, 3-20 chars).
    """
    if not username or not isinstance(username, str):
        return False
    if len(username) < 3 or len(username) > 20:
        return False
    # Allow alphanumeric and underscores only
    return bool(re.match(r'^\w+$', username))

def validate_password_strength(password):
    """
    Checks if the password meets basic strength requirements.
    (At least 6 chars).
    """
    if not password or not isinstance(password, str):
        return False
    if len(password) < 6:
        return False
    return True

def validate_vehicle_number(vehicle_number):
    """
    Basic validation for vehicle number (alphanumeric, roughly 4-15 chars).
    """
    if not vehicle_number or not isinstance(vehicle_number, str):
        return False
    # Strip spaces and hyphens for length check
    clean_number = re.sub(r'[\s-]', '', vehicle_number)
    if len(clean_number) < 4 or len(clean_number) > 15:
        return False
    return True

def validate_email_format(email):
    """
    Simple regex check for email format.
    """
    if not email or not isinstance(email, str):
        return False
    # Basic email regex
    email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(email_regex, email))