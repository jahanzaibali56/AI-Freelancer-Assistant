from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection
from ai_service import generate_ai_content
from decimal import Decimal
from money import decimal_amount


gig_pricing_bp = Blueprint("gig_pricing", __name__)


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


@gig_pricing_bp.route("/gigs/generate", methods=["POST"])
@jwt_required()
def generate_gig():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["service_category", "skills", "experience_level", "delivery_time", "features", "revisions"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "All gig fields are required"}), 400

    content, provider = generate_ai_content("gig_description", data)
    seo_keywords = data.get("seo_keywords") or f"{data['service_category']}, {data['skills']}, freelance service, fast delivery"
    faq_suggestions = data.get("faq_suggestions") or "Q: What do you need to start?\nA: Project details, requirements, and references.\n\nQ: Do you offer revisions?\nA: Yes, revisions are included as selected."

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO gig_descriptions
        (user_id, service_category, skills, experience_level, delivery_time, features, revisions, description, seo_keywords, faq_suggestions, ai_provider)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, data["service_category"], data["skills"], data["experience_level"], data["delivery_time"], data["features"], data["revisions"], content, seo_keywords, faq_suggestions, provider),
    )
    gig_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM gig_descriptions WHERE id=%s AND user_id=%s", (gig_id, user_id))
    gig = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "gig", f"Generated gig for {data['service_category']}")
    return jsonify({"message": "Gig description generated successfully", "gig": gig})


@gig_pricing_bp.route("/gigs", methods=["GET"])
@jwt_required()
def get_gigs():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM gig_descriptions WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    gigs = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"gigs": gigs})


@gig_pricing_bp.route("/gigs/<int:gig_id>", methods=["DELETE"])
@jwt_required()
def delete_gig(gig_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM gig_descriptions WHERE id=%s AND user_id=%s", (gig_id, user_id))
    deleted = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()
    if not deleted:
        return jsonify({"message": "Gig not found"}), 404
    add_activity(user_id, "gig", "Deleted a gig description")
    return jsonify({"message": "Gig deleted"})


@gig_pricing_bp.route("/pricing/calculate", methods=["POST"])
@jwt_required()
def calculate_pricing():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["hourly_rate", "estimated_hours", "project_complexity", "urgency"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "Hourly rate, estimated hours, complexity, and urgency are required"}), 400

    complexity = data["project_complexity"]
    urgency = data["urgency"]
    if not isinstance(complexity, str) or not isinstance(urgency, str):
        return jsonify({"message": "Select a project complexity and urgency"}), 400

    complexity_factors = {"Low": "1", "Medium": "1.25", "High": "1.5", "Expert": "1.8"}
    urgency_factors = {"Normal": "1", "Fast": "1.2", "Urgent": "1.5"}
    if complexity not in complexity_factors or urgency not in urgency_factors:
        return jsonify({"message": "Select a project complexity and urgency"}), 400

    try:
        hourly_rate = decimal_amount(data["hourly_rate"])
        estimated_hours = decimal_amount(data["estimated_hours"])
        additional_charges = decimal_amount(data.get("additional_charges") or 0)
        tax = decimal_amount(data.get("tax") or 0)
        subtotal = (hourly_rate * estimated_hours * Decimal(complexity_factors[complexity])
                    * Decimal(urgency_factors[urgency])) + additional_charges
        suggested_price = decimal_amount(subtotal * (1 + tax / 100))
    except ValueError as error:
        return jsonify({"message": str(error)}), 400

    recommended_delivery_time = "1-2 days" if estimated_hours <= 8 else "3-5 days" if estimated_hours <= 25 else "1-2 weeks"

    ai_text, provider = generate_ai_content("pricing", {**data, "suggested_price": suggested_price})

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO pricing_history
        (user_id, hourly_rate, estimated_hours, project_complexity, urgency, additional_charges, tax, suggested_price, recommended_delivery_time, market_analysis, service_improvement_tips, ai_provider)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, hourly_rate, estimated_hours, data["project_complexity"], data["urgency"], additional_charges, tax, suggested_price, recommended_delivery_time, ai_text, ai_text, provider),
    )
    pricing_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM pricing_history WHERE id=%s AND user_id=%s", (pricing_id, user_id))
    pricing = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "pricing", "Calculated smart project pricing")
    return jsonify({"message": "Pricing calculated successfully", "pricing": pricing})


@gig_pricing_bp.route("/pricing", methods=["GET"])
@jwt_required()
def get_pricing_history():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM pricing_history WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    history = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"pricing_history": history})
