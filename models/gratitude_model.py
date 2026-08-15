from config.db_config import get_db_connection, get_db_cursor
from datetime import datetime, timedelta

class Gratitude:
    @staticmethod
    def add_gratitude_entry(uid, date, entry_text):
        """Add or update daily gratitude entry"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                INSERT INTO gratitude_journal (uid, date, entry_text)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                entry_text = VALUES(entry_text),
                updated_at = CURRENT_TIMESTAMP
            """
            cursor.execute(query, (uid, date, entry_text))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def get_gratitude_for_date(uid, date):
        """Get gratitude entry for specific date"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "SELECT * FROM gratitude_journal WHERE uid = %s AND date = %s"
            cursor.execute(query, (uid, date))
            return cursor.fetchone()

    @staticmethod
    def get_recent_entries(uid, limit=10):
        """Get recent gratitude entries"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT * FROM gratitude_journal 
                WHERE uid = %s 
                ORDER BY date DESC 
                LIMIT %s
            """
            cursor.execute(query, (uid, limit))
            return cursor.fetchall()

    @staticmethod
    def get_monthly_entries(uid, year, month):
        """Get all gratitude entries for a specific month"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT * FROM gratitude_journal
                WHERE uid = %s AND YEAR(date) = %s AND MONTH(date) = %s
                ORDER BY date DESC
            """
            cursor.execute(query, (uid, year, month))
            return cursor.fetchall()

    @staticmethod
    def get_entry_count(uid):
        """Get total number of gratitude entries"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "SELECT COUNT(*) as count FROM gratitude_journal WHERE uid = %s"
            cursor.execute(query, (uid,))
            result = cursor.fetchone()
            return result['count'] if result else 0

    @staticmethod
    def delete_entry(uid, date):
        """Delete a gratitude entry"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "DELETE FROM gratitude_journal WHERE uid = %s AND date = %s"
            cursor.execute(query, (uid, date))
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def get_streak(uid):
        """Calculate current gratitude journal streak"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT date FROM gratitude_journal 
                WHERE uid = %s 
                ORDER BY date DESC
            """
            cursor.execute(query, (uid,))
            entries = cursor.fetchall()
            
            if not entries:
                return 0
            
            streak = 0
            current_date = datetime.now().date()
            
            for entry in entries:
                entry_date = entry['date']
                if (current_date - entry_date).days == streak:
                    streak += 1
                else:
                    break
            
            return streak