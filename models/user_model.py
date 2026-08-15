from werkzeug.security import generate_password_hash, check_password_hash
from config.db_config import get_db_connection, get_db_cursor
from datetime import datetime

class User:
    @staticmethod
    def create_user(name, moodle_id, dob, username, password, email):
        """Create a new user"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            hashed_password = generate_password_hash(password)
            
            query = """
                INSERT INTO users (name, moodle_id, dob, username, password, email)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (name, moodle_id, dob, username, hashed_password, email))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def authenticate(username, password):
        """Authenticate user login"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "SELECT * FROM users WHERE username = %s AND is_active = TRUE"
            cursor.execute(query, (username,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                return user
            return None

    @staticmethod
    def get_user_by_id(uid):
        """Get user by ID"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "SELECT * FROM users WHERE uid = %s"
            cursor.execute(query, (uid,))
            return cursor.fetchone()