from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection
from ai_service import generate_ai_content
from pdf_utils import create_pdf

proposal_bp = Blueprint("proposals", __name__)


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


@proposal_bp.route("/generate", methods=["POST"])
@jwt_required()
def generate_proposal():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["client_name", "project_title", "project_description", "skills", "budget", "timeline", "tone"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "All proposal fields are required"}), 400

    content, provider = generate_ai_content("proposal", data)
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO proposals
        (user_id, client_name, project_title, project_description, skills, budget, timeline, tone, content, ai_provider)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, data["client_name"], data["project_title"], data["project_description"], data["skills"], data["budget"], data["timeline"], data["tone"], content, provider),
    )
    proposal_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM proposals WHERE id = %s AND user_id = %s", (proposal_id, user_id))
    proposal = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "proposal", f"Generated proposal for {data['client_name']}")
    return jsonify({"message": "Proposal generated successfully", "proposal": proposal})


@proposal_bp.route("", methods=["GET"])
@jwt_required()
def get_proposals():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM proposals WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
    proposals = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"proposals": proposals})


@proposal_bp.route("/<int:proposal_id>", methods=["PUT"])
@jwt_required()
def update_proposal(proposal_id):
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        UPDATE proposals
        SET client_name=%s, project_title=%s, project_description=%s, skills=%s, budget=%s, timeline=%s, tone=%s, content=%s
        WHERE id=%s AND user_id=%s
        """,
        (data.get("client_name"), data.get("project_title"), data.get("project_description"), data.get("skills"), data.get("budget"), data.get("timeline"), data.get("tone"), data.get("content"), proposal_id, user_id),
    )
    connection.commit()
    cursor.execute("SELECT * FROM proposals WHERE id=%s AND user_id=%s", (proposal_id, user_id))
    proposal = cursor.fetchone()
    cursor.close()
    connection.close()
    if not proposal:
        return jsonify({"message": "Proposal not found"}), 404
    add_activity(user_id, "proposal", "Updated a proposal")
    return jsonify({"message": "Proposal updated", "proposal": proposal})


@proposal_bp.route("/<int:proposal_id>", methods=["DELETE"])
@jwt_required()
def delete_proposal(proposal_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM proposals WHERE id=%s AND user_id=%s", (proposal_id, user_id))
    deleted = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()
    if not deleted:
        return jsonify({"message": "Proposal not found"}), 404
    add_activity(user_id, "proposal", "Deleted a proposal")
    return jsonify({"message": "Proposal deleted"})


@proposal_bp.route("/<int:proposal_id>/regenerate", methods=["POST"])
@jwt_required()
def regenerate_proposal(proposal_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM proposals WHERE id=%s AND user_id=%s", (proposal_id, user_id))
    old = cursor.fetchone()
    if not old:
        cursor.close()
        connection.close()
        return jsonify({"message": "Proposal not found"}), 404
    content, provider = generate_ai_content("proposal", old)
    cursor.execute("UPDATE proposals SET content=%s, ai_provider=%s WHERE id=%s", (content, provider, proposal_id))
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM proposals WHERE id=%s AND user_id=%s", (proposal_id, user_id))
    proposal = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "proposal", "Regenerated a proposal")
    return jsonify({"message": "Proposal regenerated", "proposal": proposal})


@proposal_bp.route("/<int:proposal_id>/export-pdf", methods=["GET"])
@jwt_required()
def export_proposal_pdf(proposal_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM proposals WHERE id=%s AND user_id=%s", (proposal_id, user_id))
    proposal = cursor.fetchone()
    cursor.close()
    connection.close()
    if not proposal:
        return jsonify({"message": "Proposal not found"}), 404
    pdf = create_pdf(proposal["project_title"], proposal["content"])
    return send_file(pdf, as_attachment=True, download_name=f"proposal_{proposal_id}.pdf", mimetype="application/pdf")
