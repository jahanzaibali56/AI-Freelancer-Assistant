from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from db import init_db
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.proposal_routes import proposal_bp
from routes.cover_letter_routes import cover_letter_bp
from routes.gig_pricing_routes import gig_pricing_bp
from routes.document_routes import document_bp
from routes.profile_routes import profile_bp
from routes.settings_routes import settings_bp
from routes.history_routes import history_bp
from extensions import bcrypt, jwt


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    bcrypt.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(proposal_bp, url_prefix="/api/proposals")
    app.register_blueprint(cover_letter_bp, url_prefix="/api/cover-letters")
    app.register_blueprint(gig_pricing_bp, url_prefix="/api")
    app.register_blueprint(document_bp, url_prefix="/api")
    app.register_blueprint(profile_bp, url_prefix="/api/profile")
    app.register_blueprint(settings_bp, url_prefix="/api/settings")
    app.register_blueprint(history_bp, url_prefix="/api/history")

    @app.route("/")
    def home():
        return jsonify({"message": "AI Freelancer Assistant API Running"})

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok", "database": "configured"})

    return app


if __name__ == "__main__":
    init_db()
    app = create_app()
    app.run(debug=True, port=5000)
