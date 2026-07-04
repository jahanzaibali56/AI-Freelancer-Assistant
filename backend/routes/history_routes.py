from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection

history_bp = Blueprint("history", __name__)

@history_bp.route("", methods=["GET"])
@jwt_required()
def get_all_history():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    queries = {
        "proposals": "SELECT id, project_title AS title, client_name AS subtitle, created_at FROM proposals WHERE user_id=%s ORDER BY created_at DESC",
        "cover_letters": "SELECT id, job_title AS title, company_name AS subtitle, created_at FROM cover_letters WHERE user_id=%s ORDER BY created_at DESC",
        "invoices": "SELECT id, invoice_number AS title, client_name AS subtitle, created_at FROM invoices WHERE user_id=%s ORDER BY created_at DESC",
        "contracts": "SELECT id, 'Contract' AS title, client_details AS subtitle, created_at FROM contracts WHERE user_id=%s ORDER BY created_at DESC",
        "gigs": "SELECT id, service_category AS title, skills AS subtitle, created_at FROM gig_descriptions WHERE user_id=%s ORDER BY created_at DESC",
        "pricing": "SELECT id, suggested_price AS title, project_complexity AS subtitle, created_at FROM pricing_history WHERE user_id=%s ORDER BY created_at DESC",
        "client_replies": "SELECT id, reply_tone AS title, client_message AS subtitle, created_at FROM client_replies WHERE user_id=%s ORDER BY created_at DESC",
    }
    history = {}
    for key, query in queries.items():
        cursor.execute(query, (user_id,))
        history[key] = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"history": history})
