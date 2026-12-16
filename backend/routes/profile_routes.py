from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from extensions import bcrypt
from routes.auth_routes import json_fields, password_error, text_field
from db import get_db_connection

profile_bp = Blueprint("profile", __name__)

def add_activity(user_id, activity_type, description):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO activities (user_id, activity_type, description) VALUES (%s, %s, %s)",
        (user_id, activity_type, description),
    )
    connection.commit()
    cursor.close()
    connection.close()

@profile_bp.route("", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT u.id, u.name, u.email, u.is_verified,
               p.profession, p.skills, p.experience_level, p.bio, p.profile_image, p.ai_credits
        FROM users u
        LEFT JOIN user_profiles p ON u.id = p.user_id
        WHERE u.id=%s
    """, (user_id,))
    profile = cursor.fetchone()
    cursor.close()
    connection.close()
    return jsonify({"profile": profile})

@profile_bp.route("", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"message": "Name is required"}), 400
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("UPDATE users SET name=%s WHERE id=%s", (name, user_id))
    cursor.execute("SELECT id FROM user_profiles WHERE user_id=%s", (user_id,))
    if cursor.fetchone():
        cursor.execute("""
            UPDATE user_profiles
            SET profession=%s, skills=%s, experience_level=%s, bio=%s, profile_image=%s
            WHERE user_id=%s
        """, (
            data.get("profession"), data.get("skills"), data.get("experience_level"),
            data.get("bio"), data.get("profile_image"), user_id
        ))
    else:
        cursor.execute("""
            INSERT INTO user_profiles (user_id, profession, skills, experience_level, bio, profile_image)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, data.get("profession"), data.get("skills"), data.get("experience_level"), data.get("bio"), data.get("profile_image")))
    connection.commit()
    cursor.execute("""
        SELECT u.id, u.name, u.email, p.profession, p.skills, p.experience_level, p.bio, p.profile_image, p.ai_credits
        FROM users u LEFT JOIN user_profiles p ON u.id=p.user_id WHERE u.id=%s
    """, (user_id,))
    profile = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "profile", "Updated profile information")
    return jsonify({"message": "Profile updated", "profile": profile})

@profile_bp.route("/change-password", methods=["PUT"])
@jwt_required()
def change_password():
    user_id = get_jwt_identity()
    data = json_fields()
    current_password = text_field(data, "current_password")
    new_password = text_field(data, "new_password")
    if not current_password or not new_password:
        return jsonify({"message": "Current password and new password are required"}), 400
    if message := password_error(new_password):
        return jsonify({"message": message}), 400
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT password_hash FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or password_error(current_password) or not bcrypt.check_password_hash(user["password_hash"], current_password):
        cursor.close()
        connection.close()
        return jsonify({"message": "Current password is incorrect"}), 400
    password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
    cursor.execute("UPDATE users SET password_hash=%s, reset_token=NULL WHERE id=%s", (password_hash, user_id))
    connection.commit()
    cursor.close()
    connection.close()
    add_activity(user_id, "security", "Changed account password")
    return jsonify({"message": "Password changed successfully"})
