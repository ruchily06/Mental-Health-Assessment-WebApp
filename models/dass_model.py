from config.db_config import get_db_connection, get_db_cursor

class DASS:
    @staticmethod
    def save_assessment(uid, depression_score, anxiety_score, stress_score):
        """Save DASS assessment results"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                INSERT INTO dass (uid, depression_score, anxiety_score, stress_score)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (uid, depression_score, anxiety_score, stress_score))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def get_latest_assessment(uid):
        """Get user's most recent DASS assessment"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT * FROM dass
                WHERE uid = %s
                ORDER BY test_date DESC
                LIMIT 1
            """
            cursor.execute(query, (uid,))
            return cursor.fetchone()

    @staticmethod
    def get_assessment_history(uid, limit=10):
        """Get user's assessment history"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT * FROM dass
                WHERE uid = %s
                ORDER BY test_date DESC
                LIMIT %s
            """
            cursor.execute(query, (uid, limit))
            return cursor.fetchall()