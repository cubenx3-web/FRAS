import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import sys, os
from datetime import datetime
# Database connection
DB_NAME = "database\\system_data.db"
CLASS_NAME = "None"
CLASS_NAME = sys.argv[1].capitalize()


def fetch_data():
    """Retrieve data from class_report for the specified class_name."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM class_report WHERE class_name=?", (CLASS_NAME,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def populate_table():
    """Display data in the table."""
    for row in tree.get_children():
        tree.delete(row)

    data = fetch_data()
    for row in data:
        tree.insert("", tk.END, values=row)

def update_row():
    """Update or insert a row into class_report."""
    selected_item = tree.selection()

    if selected_item:
        row_data = tree.item(selected_item)["values"]
        student_id = row_data[0]
    else:
        student_id = simpledialog.askinteger("Input", "Enter Student ID:")

    name = simpledialog.askstring("Input", "Enter Name:")
    timestamp = simpledialog.askstring("Input", "Enter Timestamp ( HH:MM:SS):")
    date_stamp = simpledialog.askstring("Input", "Enter Date Stamp (YYYY-MM-DD):")
    lec_name = simpledialog.askstring("Input", "Enter Lecturer Name:")
    start_time = simpledialog.askstring("Input", "Enter Start Time (HH:MM):")
    end_time = simpledialog.askstring("Input", "Enter End Time (HH:MM):")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO class_report (id, name, timestamp, class_name, date_stamp, lecName, startTime, endTime)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
        name=excluded.name, timestamp=excluded.timestamp, date_stamp=excluded.date_stamp,
        lecName=excluded.lecName, startTime=excluded.startTime, endTime=excluded.endTime;
    """, (student_id, name, timestamp, CLASS_NAME, date_stamp, lec_name, start_time, end_time))

    conn.commit()
    conn.close()
    populate_table()
    messagebox.showinfo("Success", "Record Updated Successfully!")


def delete_row():
    """Delete selected row."""
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Warning", "No record selected!")
        return

    row_data = tree.item(selected_item)["values"]
    student_id = row_data[0]
    date = row_data[4]
    time_stamp = row_data[2]

    if messagebox.askyesno("Confirm", f"Delete record of ID {student_id}?"):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM class_report WHERE id=? AND class_name=? AND date_stamp=? AND timestamp=?", (student_id, CLASS_NAME, date, time_stamp))
        conn.commit()
        conn.close()
        populate_table()
        messagebox.showinfo("Success", "Record Deleted Successfully!")


def export_to_pdf():
    """Export class_report to a PDF file."""
    data = fetch_data()
    if not data:
        messagebox.showwarning("Warning", "No records found for export!")
        return

    folder_path = f"class_reports\\{CLASS_NAME}"

    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Folder '{folder_path}' created successfully.")
    else:
        print(f"Folder '{folder_path}' already exists.")

    datetime_stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    pdf_file = f"{folder_path}\\{CLASS_NAME.replace(' ', '_')}_Report_{datetime_stamp}.pdf"
    c = canvas.Canvas(pdf_file, pagesize=A4)
    c.setFont("Helvetica", 12)

    c.drawString(50, 800, f"Class Report - {CLASS_NAME}")
    y = 780

    headers = ["ID", "Name", "Timestamp", "Class", "Date", "Lecture", "Start Time", "End Time"]
    x_positions = [50, 100, 250, 350, 450, 550, 650, 750]

    for i, header in enumerate(headers):
        c.drawString(x_positions[i], y, header)

    y -= 20

    for row in data:
        for i, value in enumerate(row[:-1]):  # Exclude class_name
            c.drawString(x_positions[i], y, str(value))
        y -= 20
        if y < 50:
            c.showPage()
            y = 800

    c.save()
    messagebox.showinfo("Success", f"Report exported as {pdf_file}")


# Create Tkinter window
root = tk.Tk()
root.title(f"Class Report - {CLASS_NAME}")

# Create Treeview table
columns = ("ID", "Name", "Timestamp", "Class", "Date", "Lecture", "Start Time", "End Time")
tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=120)

tree.pack(pady=10)

# Buttons
btn_frame = tk.Frame(root)
btn_frame.pack()

tk.Button(btn_frame, text="Update/Add Row", command=update_row).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Delete Row", command=delete_row).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Export to PDF", command=export_to_pdf).grid(row=0, column=2, padx=10)

# Populate table
populate_table()

root.mainloop()
