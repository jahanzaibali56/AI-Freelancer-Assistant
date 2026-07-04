from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def stats():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT ai_credits FROM user_profiles WHERE user_id = %s", (user_id,))
    profile = cursor.fetchone() or {"ai_credits": 100}

    cursor.execute("SELECT COUNT(*) AS total FROM proposals WHERE user_id = %s", (user_id,))
    proposals_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM cover_letters WHERE user_id = %s", (user_id,))
    cover_letters_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT client_name) AS total FROM proposals WHERE user_id = %s", (user_id,))
    active_clients = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM gig_descriptions WHERE user_id = %s", (user_id,))
    gigs_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM pricing_history WHERE user_id = %s", (user_id,))
    pricing_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM invoices WHERE user_id = %s", (user_id,))
    invoices_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM contracts WHERE user_id = %s", (user_id,))
    contracts_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM client_replies WHERE user_id = %s", (user_id,))
    client_replies_count = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT activity_type, description, created_at
        FROM activities
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT 6
    """, (user_id,))
    activities = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify({
        "widgets": {
            "total_generated_proposals": proposals_count,
            "cover_letters_created": cover_letters_count,
            "active_clients": active_clients,
            "gig_descriptions": gigs_count,
            "pricing_calculations": pricing_count,
            "total_invoices": invoices_count,
            "contracts": contracts_count,
            "client_replies": client_replies_count,
            "ai_credits": profile["ai_credits"],
        },
        "recent_activities": activities,
        "quick_actions": [
            "Generate Proposal",
            "Create Cover Letter",
            "Generate Gig Description",
            "Calculate Smart Pricing",
            "Generate Client Reply",
            "Create Invoice",
            "Generate Contract",
        ],
    })
