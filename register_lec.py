import sqlite3
import os, sys
from tkinter import messagebox

#database
face_data = "data"
db_dir = "database"
class_dir = "class_reports"
db_file = f"{db_dir}/system_data.db"
def necessary_dir():
    os.makedirs(face_data, exist_ok=True)
    os.makedirs(db_dir, exist_ok=True)
    os.makedirs(class_dir, exist_ok=True)
necessary_dir()

# Check if the database file exists
if not os.path.exists(db_file):
    print(f"The database '{db_file}' does not exist, creating it.")
else:
    print(f"The database '{db_file}' already exists.")

# Connect to SQLite database (or create it if it doesn't exist)
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Create table if not exists
cursor.execute("""
    CREATE TABLE IF NOT EXISTS lecture (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lecture_name TEXT NOT NULL,
        class_name TEXT NOT NULL,
        password TEXT NOT NULL
    )
""")

############## ADD LEC TO DATABASE #################################################
def add_lecture(username, subj, pwd):
    lecture_name = username.capitalize()
    class_name = subj.capitalize()
    password = pwd

    query = "INSERT INTO lecture (lecture_name, class_name, password) VALUES (?, ?, ?)"
    values = (lecture_name, class_name, password)

    cursor.execute(query, values)
    print("Registration successfully!")
    print(f"{lecture_name}...{class_name}...{password}")
    conn.commit()



################ GET NAME CLASSNAME AND PASSWORD ###############################################
if len(sys.argv) != 4:  # Ensure username and password are provided
    print("Registration inputs Error")
else:
    add_lecture(sys.argv[1],sys.argv[2],sys.argv[3])

# Close the connection
cursor.close()
conn.close()
