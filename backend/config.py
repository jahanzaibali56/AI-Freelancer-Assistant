import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"))

mysql_url = urlsplit(os.getenv("MYSQL_URL") or "")
DEV_SECRET_KEY = "dev-secret-key"
DEV_JWT_SECRET_KEY = "dev-jwt-secret-key"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or DEV_SECRET_KEY
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or DEV_JWT_SECRET_KEY
    DATABASE_MANAGED = bool(os.getenv("MYSQL_URL") or os.getenv("RAILWAY_ENVIRONMENT"))
    DB_HOST = os.getenv("DB_HOST") or mysql_url.hostname or os.getenv("MYSQLHOST", "localhost")
    DB_USER = os.getenv("DB_USER") or unquote(mysql_url.username or "") or os.getenv("MYSQLUSER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", unquote(mysql_url.password or "") or os.getenv("MYSQLPASSWORD", ""))
    DB_NAME = os.getenv("DB_NAME") or unquote(mysql_url.path.lstrip("/")) or os.getenv("MYSQLDATABASE", "ai_freelancer_assistant")
    DB_PORT = int(os.getenv("DB_PORT") or mysql_url.port or os.getenv("MYSQLPORT", "3306"))
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "").rstrip("/")
    RESEND_API_KEY = os.getenv("RESEND_API_KEY", "").strip()
    RESET_EMAIL_FROM = os.getenv("RESET_EMAIL_FROM", "").strip()
