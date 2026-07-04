from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection
from ai_service import generate_ai_content
from pdf_utils import create_pdf

cover_letter_bp = Blueprint("cover_letters", __name__)


def add_activity(user_id, activity_type, description):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("INSERT INTO activities (user_id, activity_type, description) VALUES (%s, %s, %s)", (user_id, activity_type, description))
    connection.commit()
    cursor.close()
    connection.close()


@cover_letter_bp.route("/generate", methods=["POST"])
@jwt_required()
def generate_cover_letter():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["job_title", "company_name", "experience", "skills", "portfolio_url"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "All cover letter fields are required"}), 400
    content, provider = generate_ai_content("cover_letter", data)
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO cover_letters (user_id, job_title, company_name, experience, skills, portfolio_url, content, ai_provider)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, data["job_title"], data["company_name"], data["experience"], data["skills"], data["portfolio_url"], content, provider),
    )
    cover_letter_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    cover_letter = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "cover_letter", f"Generated cover letter for {data['company_name']}")
    return jsonify({"message": "Cover letter generated successfully", "cover_letter": cover_letter})


@cover_letter_bp.route("", methods=["GET"])
@jwt_required()
def get_cover_letters():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cover_letters WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    cover_letters = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"cover_letters": cover_letters})


@cover_letter_bp.route("/<int:cover_letter_id>", methods=["PUT"])
@jwt_required()
def update_cover_letter(cover_letter_id):
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        UPDATE cover_letters SET job_title=%s, company_name=%s, experience=%s, skills=%s, portfolio_url=%s, content=%s
        WHERE id=%s AND user_id=%s
        """,
        (data.get("job_title"), data.get("company_name"), data.get("experience"), data.get("skills"), data.get("portfolio_url"), data.get("content"), cover_letter_id, user_id),
    )
    connection.commit()
    cursor.execute("SELECT * FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    cover_letter = cursor.fetchone()
    cursor.close()
    connection.close()
    if not cover_letter:
        return jsonify({"message": "Cover letter not found"}), 404
    add_activity(user_id, "cover_letter", "Updated a cover letter")
    return jsonify({"message": "Cover letter updated", "cover_letter": cover_letter})


@cover_letter_bp.route("/<int:cover_letter_id>", methods=["DELETE"])
@jwt_required()
def delete_cover_letter(cover_letter_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    deleted = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()
    if not deleted:
        return jsonify({"message": "Cover letter not found"}), 404
    add_activity(user_id, "cover_letter", "Deleted a cover letter")
    return jsonify({"message": "Cover letter deleted"})


@cover_letter_bp.route("/<int:cover_letter_id>/regenerate", methods=["POST"])
@jwt_required()
def regenerate_cover_letter(cover_letter_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    old = cursor.fetchone()
    if not old:
        cursor.close()
        connection.close()
        return jsonify({"message": "Cover letter not found"}), 404
    content, provider = generate_ai_content("cover_letter", old)
    cursor.execute("UPDATE cover_letters SET content=%s, ai_provider=%s WHERE id=%s", (content, provider, cover_letter_id))
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    cover_letter = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "cover_letter", "Regenerated a cover letter")
    return jsonify({"message": "Cover letter regenerated", "cover_letter": cover_letter})


@cover_letter_bp.route("/<int:cover_letter_id>/export-pdf", methods=["GET"])
@jwt_required()
def export_cover_letter_pdf(cover_letter_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cover_letters WHERE id=%s AND user_id=%s", (cover_letter_id, user_id))
    cover_letter = cursor.fetchone()
    cursor.close()
    connection.close()
    if not cover_letter:
        return jsonify({"message": "Cover letter not found"}), 404
    pdf = create_pdf(f"Cover Letter - {cover_letter['company_name']}", cover_letter["content"])
    return send_file(pdf, as_attachment=True, download_name=f"cover_letter_{cover_letter_id}.pdf", mimetype="application/pdf")
