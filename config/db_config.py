import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change this
    'password': 'root123',  # Change this
    'database': 'mental_health_db'  # Change this
}

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        yield connection
    except Error as e:
        print(f"Database error: {e}")
        raise
    finally:
        if connection and connection.is_connected():
            connection.close()

def get_db_cursor(connection):
    """Get a dictionary cursor"""
    return connection.cursor(dictionary=True)
