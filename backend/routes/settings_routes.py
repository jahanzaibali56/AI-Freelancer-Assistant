from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection

settings_bp = Blueprint("settings", __name__)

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

DEFAULT_SETTINGS = {
    "theme": "Light",
    "api_provider": "Gemini",
    "api_key_label": "Stored in backend .env",
    "notifications_enabled": True,
    "language": "English",
}

@settings_bp.route("", methods=["GET"])
@jwt_required()
def get_settings():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM user_settings WHERE user_id=%s", (user_id,))
    settings = cursor.fetchone()
    if not settings:
        cursor.execute("""
            INSERT INTO user_settings (user_id, theme, api_provider, api_key_label, notifications_enabled, language)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, DEFAULT_SETTINGS["theme"], DEFAULT_SETTINGS["api_provider"], DEFAULT_SETTINGS["api_key_label"], DEFAULT_SETTINGS["notifications_enabled"], DEFAULT_SETTINGS["language"]))
        connection.commit()
        cursor.execute("SELECT * FROM user_settings WHERE user_id=%s", (user_id,))
        settings = cursor.fetchone()
    cursor.close()
    connection.close()
    return jsonify({"settings": settings})

@settings_bp.route("", methods=["PUT"])
@jwt_required()
def update_settings():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    theme = data.get("theme", "Light")
    api_provider = data.get("api_provider", "Gemini")
    api_key_label = data.get("api_key_label", "Stored in backend .env")
    notifications_enabled = bool(data.get("notifications_enabled", True))
    language = data.get("language", "English")
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT id FROM user_settings WHERE user_id=%s", (user_id,))
    if cursor.fetchone():
        cursor.execute("""
            UPDATE user_settings
            SET theme=%s, api_provider=%s, api_key_label=%s, notifications_enabled=%s, language=%s
            WHERE user_id=%s
        """, (theme, api_provider, api_key_label, notifications_enabled, language, user_id))
    else:
        cursor.execute("""
            INSERT INTO user_settings (user_id, theme, api_provider, api_key_label, notifications_enabled, language)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, theme, api_provider, api_key_label, notifications_enabled, language))
    connection.commit()
    cursor.execute("SELECT * FROM user_settings WHERE user_id=%s", (user_id,))
    settings = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "settings", "Updated application settings")
    return jsonify({"message": "Settings updated", "settings": settings})
