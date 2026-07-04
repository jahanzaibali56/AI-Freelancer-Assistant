from datetime import timedelta
from uuid import uuid4
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from extensions import bcrypt
from db import get_db_connection


auth_bp = Blueprint("auth", __name__)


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


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400
    if len(password) < 6:
        return jsonify({"message": "Password must be at least 6 characters"}), 400

    password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        cursor.close()
        connection.close()
        return jsonify({"message": "Email already registered"}), 409

    cursor.execute(
        "INSERT INTO users (name, email, password_hash, is_verified) VALUES (%s, %s, %s, %s)",
        (name, email, password_hash, True),
    )
    user_id = cursor.lastrowid
    cursor.execute("INSERT INTO user_profiles (user_id, ai_credits) VALUES (%s, %s)", (user_id, 100))
    connection.commit()
    cursor.close()
    connection.close()

    add_activity(user_id, "registration", "Account created successfully")
    access_token = create_access_token(identity=str(user_id), expires_delta=timedelta(days=1))
    return jsonify({"message": "Registration successful", "token": access_token, "user": {"id": user_id, "name": name, "email": email}}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()

    if not user or not bcrypt.check_password_hash(user["password_hash"], password):
        return jsonify({"message": "Invalid email or password"}), 401

    add_activity(user["id"], "login", "User logged in")
    access_token = create_access_token(identity=str(user["id"]), expires_delta=timedelta(days=1))
    return jsonify({"message": "Login successful", "token": access_token, "user": {"id": user["id"], "name": user["name"], "email": user["email"]}})


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    if not email:
        return jsonify({"message": "Email is required"}), 400

    reset_token = str(uuid4())
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()

    if user:
        cursor.execute("UPDATE users SET reset_token = %s WHERE email = %s", (reset_token, email))
        connection.commit()
        add_activity(user["id"], "password", "Password reset requested")

    cursor.close()
    connection.close()
    return jsonify({"message": "If the email exists, a reset token has been generated", "reset_token_for_testing": reset_token if user else None})


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json() or {}
    token = data.get("token", "").strip()
    new_password = data.get("new_password", "")

    if not token or not new_password:
        return jsonify({"message": "Token and new password are required"}), 400
    if len(new_password) < 6:
        return jsonify({"message": "Password must be at least 6 characters"}), 400

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT id FROM users WHERE reset_token = %s", (token,))
    user = cursor.fetchone()
    if not user:
        cursor.close()
        connection.close()
        return jsonify({"message": "Invalid reset token"}), 400

    password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
    cursor.execute("UPDATE users SET password_hash = %s, reset_token = NULL WHERE id = %s", (password_hash, user["id"]))
    connection.commit()
    cursor.close()
    connection.close()
    add_activity(user["id"], "password", "Password reset completed")
    return jsonify({"message": "Password reset successful"})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT u.id, u.name, u.email, u.is_verified, p.profession, p.skills, p.experience_level, p.bio, p.ai_credits
        FROM users u
        LEFT JOIN user_profiles p ON u.id = p.user_id
        WHERE u.id = %s
    """, (user_id,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    return jsonify({"user": user})
