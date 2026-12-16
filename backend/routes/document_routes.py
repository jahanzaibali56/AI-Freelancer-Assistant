from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from db import get_db_connection
from ai_service import generate_ai_content
from pdf_utils import create_pdf
from money import decimal_amount


document_bp = Blueprint("documents", __name__)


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


@document_bp.route("/client-replies/generate", methods=["POST"])
@jwt_required()
def generate_client_reply():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["client_message", "reply_tone"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "Client message and reply tone are required"}), 400

    content, provider = generate_ai_content("client_reply", data)
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO client_replies
        (user_id, client_message, reply_tone, generated_reply, ai_provider)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (user_id, data["client_message"], data["reply_tone"], content, provider),
    )
    reply_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM client_replies WHERE id=%s AND user_id=%s", (reply_id, user_id))
    reply = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "client reply", "Generated and saved a client reply")
    return jsonify({"message": "Client reply generated successfully", "reply": reply})


@document_bp.route("/client-replies", methods=["GET"])
@jwt_required()
def get_client_replies():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM client_replies WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    replies = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"client_replies": replies})


@document_bp.route("/client-replies/<int:reply_id>", methods=["DELETE"])
@jwt_required()
def delete_client_reply(reply_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM client_replies WHERE id=%s AND user_id=%s", (reply_id, user_id))
    deleted = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()
    if not deleted:
        return jsonify({"message": "Client reply not found"}), 404
    add_activity(user_id, "client reply", "Deleted a client reply")
    return jsonify({"message": "Client reply deleted"})


@document_bp.route("/invoices/generate", methods=["POST"])
@jwt_required()
def generate_invoice():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["client_name", "client_email", "project_title", "services", "amount", "due_date"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "Client details, project details, services, amount, and due date are required"}), 400

    try:
        amount = decimal_amount(data["amount"])
        tax = decimal_amount(data.get("tax") or 0)
        total_amount = decimal_amount(amount * (1 + tax / 100))
    except ValueError as error:
        return jsonify({"message": str(error)}), 400

    invoice_number = f"INV-{user_id}-{int(__import__('time').time())}"

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO invoices
        (user_id, invoice_number, client_name, client_email, project_title, services, amount, tax, total_amount, due_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, invoice_number, data["client_name"], data["client_email"], data["project_title"], data["services"], amount, tax, total_amount, data["due_date"]),
    )
    invoice_id = cursor.lastrowid
    connection.commit()
    cursor.execute("SELECT * FROM invoices WHERE id=%s AND user_id=%s", (invoice_id, user_id))
    invoice = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "invoice", f"Generated invoice for {data['client_name']}")
    return jsonify({"message": "Invoice generated successfully", "invoice": invoice})


@document_bp.route("/invoices", methods=["GET"])
@jwt_required()
def get_invoices():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM invoices WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    invoices = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"invoices": invoices})


@document_bp.route("/invoices/<int:invoice_id>/export-pdf", methods=["GET"])
@jwt_required()
def export_invoice_pdf(invoice_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM invoices WHERE id=%s AND user_id=%s", (invoice_id, user_id))
    invoice = cursor.fetchone()
    cursor.close()
    connection.close()
    if not invoice:
        return jsonify({"message": "Invoice not found"}), 404

    content = f"""
Invoice Number: {invoice['invoice_number']}
Client Name: {invoice['client_name']}
Client Email: {invoice['client_email']}
Project Title: {invoice['project_title']}
Services: {invoice['services']}
Amount: ${invoice['amount']}
Tax: {invoice['tax']}%
Total Amount: ${invoice['total_amount']}
Due Date: {invoice['due_date']}
Status: {invoice['status']}
"""
    pdf = create_pdf("Freelance Invoice", content)
    return send_file(pdf, as_attachment=True, download_name=f"invoice_{invoice_id}.pdf", mimetype="application/pdf")


@document_bp.route("/contracts/generate", methods=["POST"])
@jwt_required()
def generate_contract():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    required = ["client_details", "freelancer_details", "project_scope", "timeline", "payment_terms", "terms_conditions"]
    if any(not str(data.get(field, "")).strip() for field in required):
        return jsonify({"message": "All contract fields are required"}), 400

    content, provider = generate_ai_content("contract", data)
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        INSERT INTO contracts
        (user_id, client_details, freelancer_details, project_scope, timeline, payment_terms, terms_conditions, contract_content, ai_provider)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (user_id, data["client_details"], data["freelancer_details"], data["project_scope"], data["timeline"], data["payment_terms"], data["terms_conditions"], content, provider),
    )
    contract_id = cursor.lastrowid
    cursor.execute("UPDATE user_profiles SET ai_credits = GREATEST(ai_credits - 1, 0) WHERE user_id = %s", (user_id,))
    connection.commit()
    cursor.execute("SELECT * FROM contracts WHERE id=%s AND user_id=%s", (contract_id, user_id))
    contract = cursor.fetchone()
    cursor.close()
    connection.close()
    add_activity(user_id, "contract", "Generated a contract")
    return jsonify({"message": "Contract generated successfully", "contract": contract})


@document_bp.route("/contracts", methods=["GET"])
@jwt_required()
def get_contracts():
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM contracts WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
    contracts = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify({"contracts": contracts})


@document_bp.route("/contracts/<int:contract_id>/export-pdf", methods=["GET"])
@jwt_required()
def export_contract_pdf(contract_id):
    user_id = get_jwt_identity()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM contracts WHERE id=%s AND user_id=%s", (contract_id, user_id))
    contract = cursor.fetchone()
    cursor.close()
    connection.close()
    if not contract:
        return jsonify({"message": "Contract not found"}), 404
    pdf = create_pdf("Freelance Contract", contract["contract_content"])
    return send_file(pdf, as_attachment=True, download_name=f"contract_{contract_id}.pdf", mimetype="application/pdf")
