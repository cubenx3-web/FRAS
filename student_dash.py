import os, sys
import cv2
import tkinter
from tkinter import ttk, messagebox, simpledialog

import sqlite3
from PIL import ImageTk, Image
import subprocess, multiprocessing

#database
face_data = "data"
db_dir = "database"
DB_NAME = "database\\system_data.db"
class_dir = "class_reports"
db_file = f"{db_dir}/system_data.db"
def necessary_dir():
    os.makedirs(face_data, exist_ok=True)
    os.makedirs(db_dir, exist_ok=True)
    os.makedirs(class_dir, exist_ok=True)
necessary_dir()


# Check if the database file exists

# Connect to the SQLite database (it will create the database if it doesn't exist)
conn = sqlite3.connect(db_file)
cursor = conn.cursor()



conn.commit()

window = tkinter.Tk()
screen_width = window.winfo_screenwidth() - 20
screen_height = window.winfo_screenheight()-80

icon_path = ImageTk.PhotoImage(file="logo.png")
face_img = ImageTk.PhotoImage(file = "images\\face3.jpeg")
bg_img = ImageTk.PhotoImage(file = "images\\backG.jpg")
dash_img = ImageTk.PhotoImage(file="images\\futureBg.jpg")

window.iconphoto(True, icon_path)
window.geometry(f"{screen_width}x{screen_height}+0+0")
window.resizable(width=False, height=False)
window.title("F.R.A.S")

background = tkinter.Label(window, image=bg_img)
background.place(relwidth=1, relheight=1)

home_img= ImageTk.PhotoImage(file="images\\home_Icon2.jpg")
home_button= tkinter.Button(window, image=home_img, bg="dark blue", activebackground="green")
home_button.config(command=lambda : gotto_home())
home_button.place(x=10,y=10, width=50, height=50)

dashFrame = tkinter.Frame(window, bg="black", width= screen_width, height=400)
dash_bg = tkinter.Label(dashFrame,bg="black")
dash_bg.place(relwidth=1, relheight=1)

def gotto_home():
    subprocess.Popen(["python", "homePage.py"])
    window.destroy()


def dashboard(std_id, studentName):
    print(f"{std_id}:{studentName} on dashboard")
    heading_label.config(text=f"Welcome  {studentName}")
    get_student_report(std_id)

    # Labels

heading_label = tkinter.Label(window, text="", font=("Arial", 20), bg="dark blue", fg="white")
heading_label.place(x=500, y=20)
total_subject_label = tkinter.Label(window, text="Total Subjects: 0", font=("Arial", 20), bg="dark blue", fg="white")
total_subject_label.place(x=70, y=150)
total_class_label = tkinter.Label(window, text="Total Classes: 0", font=("Arial", 20), bg="dark blue", fg="white")
total_class_label.place(x=350, y=150)
attended_class_label =tkinter.Label(window, text="Classes Attended: 0", font=("Arial", 20), bg="dark blue", fg="light green")
attended_class_label.place(x=630, y=150)
missed_class_label = tkinter.Label(window, text="Missed Classes: 0", font=("Arial", 20), bg="dark blue", fg="red")
missed_class_label.place(x=960, y=150)

# Table (Treeview)
columns = ("ID", "Name", "Timestamp", "Class Name", "Date", "Lecturer", "Start Time", "End Time")
tree = ttk.Treeview(dashFrame, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=120)

tree.place(relheight=1, relwidth=1 )

dashFrame.place( rely=0.3)


def get_student_report(student_id):
    """Fetch individual student class report."""
    #student_id = simpledialog.askinteger("Input", "Enter Subject:")
    #if not student_id:
        #return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Get student data
    cursor.execute("SELECT * FROM class_report WHERE id=?", (student_id,))
    student_data = cursor.fetchall()

    # Get unique subjects count
    cursor.execute("SELECT COUNT(DISTINCT class_name) FROM class_report" )
    total_subjects = cursor.fetchone()[0]

    # Get unique class sessions count (startTime without repetition)
    cursor.execute("SELECT COUNT(DISTINCT startTime) FROM class_report")
    total_classes = cursor.fetchone()[0]

    # Get attendance count
    cursor.execute("SELECT COUNT(*) FROM class_report WHERE id=?", (student_id,))
    classes_attended = cursor.fetchone()[0]

    conn.close()
    missed_classes = int(total_classes)- int(classes_attended)
    if not student_data:
        messagebox.showwarning("Warning", f"No records found for Student ID {student_id}")
        return

    # Update labels
    total_subject_label.config(text=f"Total Subjects: {total_subjects}")
    total_class_label.config(text=f"Total Classes: {total_classes}")
    attended_class_label.config(text=f"Classes Attended: {classes_attended}")
    missed_class_label.config(text=f"Missed Classes: {missed_classes}")

    # Populate table
    for row in tree.get_children():
        tree.delete(row)

    for row in student_data:
        tree.insert("", tkinter.END, values=row)


dashboard(sys.argv[1], sys.argv[2])


window.mainloop()
conn.close()