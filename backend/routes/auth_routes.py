from datetime import timedelta
from hashlib import sha256
import re
from uuid import uuid4

import requests
from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from itsdangerous import BadData, URLSafeTimedSerializer
from mysql.connector import IntegrityError, errorcode

from db import get_db_connection
from extensions import bcrypt


auth_bp = Blueprint("auth", __name__)
EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
RESET_MAX_AGE = 30 * 60


def json_fields():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text_field(data, key):
    value = data.get(key)
    return value if isinstance(value, str) else ""


def password_error(password):
    if len(password) < 6:
        return "Password must be at least 6 characters"
    if len(password.encode("utf-8", errors="replace")) > 72:
        return "Password must be at most 72 bytes"
    if "\0" in password or any(0xD800 <= ord(char) <= 0xDFFF for char in password):
        return "Password contains unsupported characters"
    return None


def add_activity(cursor, user_id, activity_type, description):
    cursor.execute(
        "INSERT INTO activities (user_id, activity_type, description) VALUES (%s, %s, %s)",
        (user_id, activity_type, description),
    )


def session_response(user, message, status=200):
    token = create_access_token(identity=str(user["id"]), expires_delta=timedelta(days=1))
    return jsonify({"message": message, "token": token, "user": user}), status


@auth_bp.post("/register")
def register():
    data = json_fields()
    name = text_field(data, "name").strip()
    email = text_field(data, "email").strip().lower()
    password = text_field(data, "password")

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400
    if len(name) > 100:
        return jsonify({"message": "Name must be at most 100 characters"}), 400
    if len(email) > 150 or not EMAIL_PATTERN.fullmatch(email):
        return jsonify({"message": "Enter a valid email address"}), 400
    if message := password_error(password):
        return jsonify({"message": message}), 400

    password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
    with get_db_connection() as connection, connection.cursor() as cursor:
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password_hash, is_verified) VALUES (%s, %s, %s, %s)",
                (name, email, password_hash, True),
            )
        except IntegrityError as error:
            if error.errno == errorcode.ER_DUP_ENTRY:
                return jsonify({"message": "Email already registered"}), 409
            raise

        user_id = cursor.lastrowid
        cursor.execute("INSERT INTO user_profiles (user_id, ai_credits) VALUES (%s, 100)", (user_id,))
        add_activity(cursor, user_id, "registration", "Account created successfully")
        connection.commit()

    return session_response({"id": user_id, "name": name, "email": email}, "Registration successful", 201)


@auth_bp.post("/login")
def login():
    data = json_fields()
    email = text_field(data, "email").strip().lower()
    password = text_field(data, "password")

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT id, name, email, password_hash FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if not user or password_error(password) or not bcrypt.check_password_hash(user["password_hash"], password):
            return jsonify({"message": "Invalid email or password"}), 401

        del user["password_hash"]
        add_activity(cursor, user["id"], "login", "User logged in")
        connection.commit()

    return session_response(user, "Login successful")


def reset_serializer():
    return URLSafeTimedSerializer(current_app.secret_key, salt="password-reset")


@auth_bp.post("/forgot-password")
def forgot_password():
    email = text_field(json_fields(), "email").strip().lower()
    if len(email) > 150 or not EMAIL_PATTERN.fullmatch(email):
        return jsonify({"message": "Enter a valid email address"}), 400

    config = current_app.config
    if not all(config[key] for key in ("FRONTEND_ORIGIN", "RESEND_API_KEY", "RESET_EMAIL_FROM")):
        return jsonify({"message": "Password reset email is unavailable. Contact support for help."}), 503

    nonce = uuid4().hex
    with get_db_connection() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if user:
            user_id = user[0]
            cursor.execute(
                "UPDATE users SET reset_token = %s WHERE id = %s",
                (sha256(nonce.encode()).hexdigest(), user_id),
            )
            connection.commit()

    if user:
        token = reset_serializer().dumps([user_id, nonce])
        link = f"{config['FRONTEND_ORIGIN']}/forgot-password?token={token}"
        try:
            response = requests.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {config['RESEND_API_KEY']}"},
                json={
                    "from": config["RESET_EMAIL_FROM"],
                    "to": [email],
                    "subject": "Reset your AI Freelancer Assistant password",
                    "text": f"Open this link within 30 minutes to reset your password.\n\n{link}",
                },
                timeout=8,
            )
            response.raise_for_status()
        except requests.RequestException as error:
            current_app.logger.warning("Password reset email failed (%s)", type(error).__name__)

    return jsonify({"message": "If an account matches that email, you’ll receive a password reset link."})


@auth_bp.post("/reset-password")
def reset_password():
    data = json_fields()
    token = text_field(data, "token").strip()
    new_password = text_field(data, "new_password")
    if not token or not new_password:
        return jsonify({"message": "Token and new password are required"}), 400
    if message := password_error(new_password):
        return jsonify({"message": message}), 400

    invalid_token = {"message": "Invalid or expired password reset link"}
    try:
        user_id, nonce = reset_serializer().loads(token, max_age=RESET_MAX_AGE)
    except BadData:
        return jsonify(invalid_token), 400

    password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
    with get_db_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            "UPDATE users SET password_hash = %s, reset_token = NULL WHERE id = %s AND reset_token = %s",
            (password_hash, user_id, sha256(nonce.encode()).hexdigest()),
        )
        if cursor.rowcount != 1:
            return jsonify(invalid_token), 400

        add_activity(cursor, user_id, "password", "Password reset completed")
        connection.commit()

    return jsonify({"message": "Password reset successful"})


@auth_bp.get("/me")
@jwt_required()
def me():
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT u.id, u.name, u.email, u.is_verified, p.profession, p.skills, p.experience_level, p.bio, p.ai_credits
            FROM users u
            LEFT JOIN user_profiles p ON u.id = p.user_id
            WHERE u.id = %s
        """, (get_jwt_identity(),))
        user = cursor.fetchone()

    if user is None:
        return jsonify({"message": "Account no longer exists"}), 401
    return jsonify({"user": user})
