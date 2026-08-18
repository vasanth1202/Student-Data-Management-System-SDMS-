import sqlite3
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "database.db")


connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        course TEXT NOT NULL,
        age INTEGER NOT NULL,
        phone TEXT NOT NULL,
        image TEXT
    )
    """
)

connection.commit()
connection.close()

print("Database initialized successfully")