import sqlite3
import pandas as pd
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="tracker.db"):
        self.db_path = db_path
        self.init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Initialize the database tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Expenses Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    description TEXT
                )
            ''')
            # Income Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS income (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    source TEXT NOT NULL,
                    amount REAL NOT NULL,
                    description TEXT
                )
            ''')
            conn.commit()

    def add_record(self, table, data):
        """
        Generic method to add a record.
        data should be a dictionary where keys match column names.
        """
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, list(data.values()))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Database Error: {e}")
            return None

    def get_records(self, table):
        """Fetch all records from a specified table as a Pandas DataFrame."""
        query = f"SELECT * FROM {table}"
        with self._get_connection() as conn:
            return pd.read_sql_query(query, conn)

    def delete_record(self, table, record_id):
        """Delete a record by its ID."""
        query = f"DELETE FROM {table} WHERE id = ?"
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (record_id,))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Database Error: {e}")
            return False

    def update_record(self, table, record_id, data):
        """
        Update a record by its ID.
        data should be a dictionary of columns to update.
        """
        set_clause = ', '.join([f"{key} = ?" for key in data.keys()])
        values = list(data.values())
        values.append(record_id)
        query = f"UPDATE {table} SET {set_clause} WHERE id = ?"

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, values)
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Database Error: {e}")
            return False
