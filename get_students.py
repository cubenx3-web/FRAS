import sqlite3
import tkinter as tk
from tkinter import messagebox
from datetime import datetime


# Function to connect to the SQLite database
def connect_db(db_name="database/system_data.db"):
    conn = sqlite3.connect(db_name)
    return conn


# Function to create the attendance table (only if it doesn't exist)
def create_table(conn):
    with conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS credential (
            std_id TEXT PRIMARY KEY,
            std_name TEXT NOT NULL
        )
        """)


# Function to fetch all students from the database
def get_students(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT std_id, std_name FROM credential")
    return cursor.fetchall()


# Function to remove a student from the database
def remove_student(student_id, conn):
    with conn:
        conn.execute("DELETE FROM credential WHERE std_id = ?", (student_id,))
    print(f"Student with ID {student_id} removed.")


# Function to update the student list displayed in the GUI
def update_student_list(conn, grid_frame):
    # Clear the grid frame (remove old widgets)
    for widget in grid_frame.winfo_children():
        widget.destroy()

    # Get all students from the database
    students = get_students(conn)

    # Create labels and remove buttons for each student in a grid layout
    row = 0
    for student in students:
        student_id, student_name = student

        # Create the ID and Name label
        id_label = tk.Label(grid_frame, text=student_id, font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white", anchor='w')
        id_label.grid(row=row, column=0, padx=5, pady=5)

        name_label = tk.Label(grid_frame, text=student_name, width=30,font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white", anchor='w')
        name_label.grid(row=row, column=1, padx=5, pady=5)

        # Create the Remove button
        remove_button = tk.Button(grid_frame, text="Remove",
                                  command=lambda student_id=student_id: on_remove_button_click(student_id, conn,
                                                                                               grid_frame))
        remove_button.grid(row=row, column=2, padx=5, pady=5)

        row += 1

    print(f"Student list updated.")


# Function to handle the removal of a student when the button is clicked
def on_remove_button_click(student_id, conn, grid_frame):
    remove_student(student_id, conn)
    update_student_list(conn, grid_frame)
    messagebox.showinfo("Success", f"Student with ID {student_id} removed!")


# GUI Setup
def setup_gui():
    conn = connect_db()  # Connect to the database
    create_table(conn)  # Ensure the table exists

    # Set up the Tkinter window
    window = tk.Tk()
    window.title("Student Database")
    window.config(bg="#111a36")

    # Create a frame to hold the student list in a grid layout
    grid_frame = tk.Frame(window)
    grid_frame.pack(pady=20)
    grid_frame.config(bg="#111a36")

    # Update student list and buttons on window load
    update_student_list(conn, grid_frame)

    # Run the Tkinter window loop
    window.mainloop()


if __name__ == "__main__":
    setup_gui()
