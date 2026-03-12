import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS books (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     title TEXT NOT NULL,
#     author TEXT NOT NULL,
#     price INTEGER,
#     image TEXT
#     )
# """)
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    course TEXT NOT NULL,
    age INTEGER,
    phone INTEGER,
    image TEXT
)
""")
connection.commit()
connection.close()

print("Database initialized successfully")