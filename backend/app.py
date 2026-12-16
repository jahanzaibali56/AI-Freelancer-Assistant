import os

from flask import Flask, jsonify
from flask_cors import CORS
from config import Config, DEV_JWT_SECRET_KEY, DEV_SECRET_KEY
from db import DatabaseUnavailable, get_db_connection, init_db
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

    if os.getenv("RAILWAY_ENVIRONMENT") and (
        Config.SECRET_KEY in {DEV_SECRET_KEY, "change_this_secret_key"}
        or Config.JWT_SECRET_KEY in {DEV_JWT_SECRET_KEY, "change_this_jwt_secret_key"}
    ):
        raise RuntimeError("Set SECRET_KEY and JWT_SECRET_KEY for the Railway service")

    CORS(app, resources={r"/api/*": {"origins": Config.FRONTEND_ORIGIN or "*"}})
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
        with get_db_connection() as connection, connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM users LIMIT 1")
            cursor.fetchone()
        return jsonify({"status": "ok", "database": "connected"})

    @app.errorhandler(DatabaseUnavailable)
    def database_unavailable(error):
        app.logger.error("MySQL connection failed", exc_info=error)
        return jsonify({"message": "The database is temporarily unavailable. Try again shortly."}), 503

    return app


app = create_app()


if __name__ == "__main__":
    init_db(create_database=not Config.DATABASE_MANAGED)
    app.run(port=int(os.getenv("PORT", "5000")))
