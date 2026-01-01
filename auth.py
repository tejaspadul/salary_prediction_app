import re
from database import users_collection
from werkzeug.security import generate_password_hash, check_password_hash

def validate_password_strength(password):
    """
    Returns (True, "Valid") or (False, Error Message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, "Valid"

def register_user(username, password):
    if users_collection.find_one({"username": username}):
        return False

    users_collection.insert_one({
        "username": username,
        "password": generate_password_hash(password)
    })
    return True


def login_user(username, password):
    user = users_collection.find_one({"username": username})
    if not user:
        return False

    return check_password_hash(user["password"], password)

def reset_password(username, new_password):
    user = users_collection.find_one({"username": username})
    if not user:
        return False
    
    users_collection.update_one(
        {"username": username},
        {"$set": {"password": generate_password_hash(new_password)}}
    )
    return True

def change_password(username, old_password, new_password):
    user = users_collection.find_one({"username": username})
    if not user:
        return False, "User not found"
    
    if not check_password_hash(user["password"], old_password):
        return False, "Incorrect old password"
    
    users_collection.update_one(
        {"username": username},
        {"$set": {"password": generate_password_hash(new_password)}}
    )
    return True, "Password updated successfully"

def delete_user_account(username):
    # Delete user profile
    users_collection.delete_one({"username": username})
    # Delete all predictions (Optional: or keep them as anonymized?)
    # User requested "Delete account", usually implies wiping data.
    from database import predictions_collection
    predictions_collection.delete_many({"username": username})
    return True
