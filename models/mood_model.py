from config.db_config import get_db_connection, get_db_cursor
from datetime import datetime, timedelta

class Mood:
    @staticmethod
    def add_mood_entry(uid, date, mood_value, note):
        """Add or update daily mood entry"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                INSERT INTO moods (uid, date, mood_value, note)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                mood_value = VALUES(mood_value),
                note = VALUES(note),
                updated_at = CURRENT_TIMESTAMP
            """
            cursor.execute(query, (uid, date, mood_value, note))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def get_mood_for_date(uid, date):
        """Get mood entry for specific date"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = "SELECT * FROM moods WHERE uid = %s AND date = %s"
            cursor.execute(query, (uid, date))
            return cursor.fetchone()

    @staticmethod
    def get_monthly_moods(uid, year, month):
        """Get all moods for a specific month"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT m.*, mc.mood_label, mc.color_code
                FROM moods m
                LEFT JOIN mood_categories mc ON m.mood_value = mc.mood_value
                WHERE m.uid = %s AND YEAR(m.date) = %s AND MONTH(m.date) = %s
                ORDER BY m.date DESC
            """
            cursor.execute(query, (uid, year, month))
            return cursor.fetchall()

    @staticmethod
    def get_monthly_analysis(uid, year, month):
        """Calculate monthly mood statistics"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT 
                    COUNT(*) as total_entries,
                    AVG(mood_value) as avg_mood,
                    MIN(mood_value) as lowest_mood,
                    MAX(mood_value) as highest_mood,
                    VARIANCE(mood_value) as mood_variance
                FROM moods
                WHERE uid = %s AND YEAR(date) = %s AND MONTH(date) = %s
            """
            cursor.execute(query, (uid, year, month))
            stats = cursor.fetchone()
            
            # Get most common mood
            query2 = """
                SELECT mood_value, COUNT(*) as count
                FROM moods
                WHERE uid = %s AND YEAR(date) = %s AND MONTH(date) = %s
                GROUP BY mood_value
                ORDER BY count DESC
                LIMIT 1
            """
            cursor.execute(query2, (uid, year, month))
            most_common = cursor.fetchone()
            
            if stats and most_common:
                stats['most_common_mood'] = most_common['mood_value']
            
            return stats

    @staticmethod
    def get_mood_trend(uid, days=30):
        """Get mood trend for last N days"""
        with get_db_connection() as conn:
            cursor = get_db_cursor(conn)
            query = """
                SELECT date, mood_value, note
                FROM moods
                WHERE uid = %s AND date >= DATE_SUB(CURRENT_DATE(), INTERVAL %s DAY)
                ORDER BY date ASC
            """
            cursor.execute(query, (uid, days))
            return cursor.fetchall()