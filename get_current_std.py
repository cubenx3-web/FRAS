import sqlite3
import tkinter as tk
from tkinter import messagebox

# Function to connect to the SQLite database
def connect_db(db_name="database/system_data.db"):
    conn = sqlite3.connect(db_name)
    return conn

# Function to fetch data from the attendance table
def fetch_attendance_data(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, timestamp FROM attendance")
    return cursor.fetchall()

# Function to update the Tkinter window with data from the database
def update_attendance_grid(conn, grid_frame):
    # Clear the existing grid
    for widget in grid_frame.winfo_children():
        widget.destroy()

    # Fetch attendance data from the database
    data = fetch_attendance_data(conn)

    # Add headers to the grid
    headers = ['Student ID', 'Student Name', 'Timestamp']
    for col, header in enumerate(headers):
        header_label = tk.Label(grid_frame, text=header, width=20, anchor='w', font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white",)
        header_label.grid(row=0, column=col, padx=5, pady=5)

    # Add rows to the grid for each student
    row = 1
    for std_id, std_name, timestamp in data:
        std_id_label = tk.Label(grid_frame, text=std_id, width=20, anchor='w',font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white",)
        std_id_label.grid(row=row, column=0, padx=5, pady=5)

        std_name_label = tk.Label(grid_frame, text=std_name, width=20, anchor='w',font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white",)
        std_name_label.grid(row=row, column=1, padx=5, pady=5)

        timestamp_label = tk.Label(grid_frame, text=timestamp, width=20, anchor='w',font=("Comic Sans MS",10, "bold"), bg="#111a36",fg="white",)
        timestamp_label.grid(row=row, column=2, padx=5, pady=5)

        row += 1

# Function to setup the GUI
def setup_gui():
    conn = connect_db()  # Connect to the database
    window = tk.Tk()
    window.title("Current Attendance")

    # Create a frame to hold the attendance data grid
    grid_frame = tk.Frame(window)
    grid_frame.pack(padx=20, pady=20)
    grid_frame.config(bg="#111a36")

    # Update the grid with data from the attendance table
    update_attendance_grid(conn, grid_frame)

    # Run the Tkinter window loop
    window.mainloop()

if __name__ == "__main__":
    setup_gui()
