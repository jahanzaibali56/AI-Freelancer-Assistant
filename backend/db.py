import re

import mysql.connector
from mysql.connector import Error

from config import Config


class DatabaseUnavailable(RuntimeError):
    pass


def connect(database):
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=database,
        port=Config.DB_PORT,
        connection_timeout=5,
    )


def get_db_connection():
    try:
        return connect(Config.DB_NAME)
    except Error as error:
        raise DatabaseUnavailable("Could not connect to MySQL") from error


def init_db(create_database=False):
    if create_database:
        if not re.fullmatch(r"[A-Za-z0-9_]+", Config.DB_NAME):
            raise ValueError("DB_NAME must contain only letters, digits and underscores")
        with connect(None) as connection, connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.DB_NAME}`")

    with get_db_connection() as connection, connection.cursor() as cursor:
        create_tables(cursor)
        connection.commit()


def create_tables(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            is_verified BOOLEAN DEFAULT FALSE,
            reset_token VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_profiles (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            profession VARCHAR(100),
            skills TEXT,
            experience_level VARCHAR(50),
            bio TEXT,
            profile_image VARCHAR(255),
            ai_credits INT DEFAULT 100,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            activity_type VARCHAR(80) NOT NULL,
            description VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)



    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proposals (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            client_name VARCHAR(150) NOT NULL,
            project_title VARCHAR(200) NOT NULL,
            project_description TEXT NOT NULL,
            skills TEXT NOT NULL,
            budget VARCHAR(80) NOT NULL,
            timeline VARCHAR(80) NOT NULL,
            tone VARCHAR(50) NOT NULL,
            content LONGTEXT NOT NULL,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cover_letters (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            job_title VARCHAR(150) NOT NULL,
            company_name VARCHAR(150) NOT NULL,
            experience TEXT NOT NULL,
            skills TEXT NOT NULL,
            portfolio_url VARCHAR(255) NOT NULL,
            content LONGTEXT NOT NULL,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gig_descriptions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            service_category VARCHAR(150) NOT NULL,
            skills TEXT NOT NULL,
            experience_level VARCHAR(80) NOT NULL,
            delivery_time VARCHAR(80) NOT NULL,
            features TEXT NOT NULL,
            revisions VARCHAR(80) NOT NULL,
            description LONGTEXT NOT NULL,
            seo_keywords TEXT,
            faq_suggestions LONGTEXT,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pricing_history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            hourly_rate DECIMAL(10,2) NOT NULL,
            estimated_hours DECIMAL(10,2) NOT NULL,
            project_complexity VARCHAR(50) NOT NULL,
            urgency VARCHAR(50) NOT NULL,
            additional_charges DECIMAL(10,2) DEFAULT 0,
            tax DECIMAL(10,2) DEFAULT 0,
            suggested_price DECIMAL(10,2) NOT NULL,
            recommended_delivery_time VARCHAR(100),
            market_analysis LONGTEXT,
            service_improvement_tips LONGTEXT,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)



    cursor.execute("""
        CREATE TABLE IF NOT EXISTS client_replies (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            client_message LONGTEXT NOT NULL,
            reply_tone VARCHAR(50) NOT NULL,
            generated_reply LONGTEXT NOT NULL,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            invoice_number VARCHAR(80) NOT NULL,
            client_name VARCHAR(150) NOT NULL,
            client_email VARCHAR(150) NOT NULL,
            project_title VARCHAR(200) NOT NULL,
            services LONGTEXT NOT NULL,
            amount DECIMAL(10,2) NOT NULL,
            tax DECIMAL(10,2) DEFAULT 0,
            total_amount DECIMAL(10,2) NOT NULL,
            due_date VARCHAR(80) NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contracts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            client_details LONGTEXT NOT NULL,
            freelancer_details LONGTEXT NOT NULL,
            project_scope LONGTEXT NOT NULL,
            timeline VARCHAR(150) NOT NULL,
            payment_terms LONGTEXT NOT NULL,
            terms_conditions LONGTEXT NOT NULL,
            contract_content LONGTEXT NOT NULL,
            ai_provider VARCHAR(50) DEFAULT 'fallback',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL UNIQUE,
            theme VARCHAR(50) DEFAULT 'Light',
            api_provider VARCHAR(80) DEFAULT 'Gemini',
            api_key_label VARCHAR(255) DEFAULT 'Stored in backend .env',
            notifications_enabled BOOLEAN DEFAULT TRUE,
            language VARCHAR(80) DEFAULT 'English',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
