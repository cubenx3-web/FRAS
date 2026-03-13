import os, sys, multiprocessing
import cv2
import tkinter
from tkinter import *
from tkinter import filedialog, messagebox
from time import *
import time
from datetime import *
import csv
import sqlite3
from PIL import ImageTk, Image
import numpy as np
import subprocess, multiprocessing
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


print("Class In sesssion")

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

# Connect to the SQLite database (it will create the database if it doesn't exist)
conn = sqlite3.connect(db_file)
cursor = conn.cursor()


conn.commit()

window = Tk()
screen_width = window.winfo_screenwidth() - 20
screen_height = window.winfo_screenheight()-80
icon_path = PhotoImage(file="logo.png")

window.iconphoto(True, icon_path)
window.geometry(f"{screen_width}x{screen_height}+0+0")
window.resizable(width=False, height=False)
window.config(bg="#111a36")
window.title("F.R.A.S")



webcam = Label(window)
cam_status = Label(window)



attend_frame = tkinter.Frame(window,bg="#111a36")

clock = tkinter.Label(attend_frame)
std_count=tkinter.Label(attend_frame)

bg_img = ImageTk.PhotoImage(file = "images\\backG.jpg")


cap = None  # Define a global variable for the webcam
cap_counter = 0

faceCascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
clf = cv2.face.LBPHFaceRecognizer_create()
clf.read("students.yml")


lec_name = ""
class_name = ""
datestamp = ""


running = False

#type 1 registering
#type 2 attendance marking

def start_attend_webcam():
    global cap, running
    if not running:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        running = True
        attend_webcam()

def attend_webcam():
    global std_count, running
    if running:
        _, frame = cap.read()

        img = recognize(frame, clf, faceCascade)
        opencv_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGBA)
        captured_image = Image.fromarray(opencv_image)
        photo_image = ImageTk.PhotoImage(image=captured_image)
        webcam.photo_image = photo_image

        webcam.configure(image=photo_image)
        current, total = count_students()
        std_count.config(text=f"{current}/{total}")

        webcam.after(10, attend_webcam)

def draw_bounday2(img, classifier, scaleFactor, minNeighbors, color, text, clf):
    user_id =""
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
    features = classifier.detectMultiScale(gray_img, scaleFactor, minNeighbors)
    cordinates = []
    for (x, y, w, h) in features:
        cv2.rectangle(img, (x,y), (x+w,y+h), color, 2)
        id, _ =clf.predict(gray_img[y:y+h, x:x+w])
        cv2.putText(img, str(id), (x, y - 4), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 1, cv2.LINE_AA)
        user_id=id
        #MARK ATTENDANCE

        cordinates = [x, y, w, h]

    return cordinates, user_id

def recognize (img, clf, faceCascade):
    color = {"blue": (255, 0, 0), "red": (0, 0, 255), "green": (0, 255, 0)}
    coords,id = draw_bounday2(img, faceCascade, 1.3, 5, color["blue"], "FACE", clf)
    global datestamp
    #GET NAME FROM DATABASE USING id
    query = "SELECT std_name FROM credential WHERE std_id = ? "
    cursor.execute(query,(id,))
    result = cursor.fetchone()
    if result is not None:
        student_name = result[0]
        print(student_name)

        add_record(id, student_name)




    return img

def release_webcam():
    global cap, running, webcam
    if running:
        running = False
        cap.release()
        webcam.config(image="")

def class_session(lec_name,classname, state):
   global clock, webcam, cam_status, std_count,cursor, datestamp
   if state:
       create_table()
       cursor.execute("SELECT COUNT(*) FROM credential")
       total = cursor.fetchone()[0]

       datestamp = datetime.now().strftime("%H:%M:%S")


       print(classname)



       classHeadLabel = Label(attend_frame, text=classname,
                             font=("Comic Sans MS", 20, "bold"),
                             background="#111a36",
                             foreground="White",
                             ).place(relx=0.1, rely=0.1, anchor="center")
       clock.place(relx =0.9, rely=0.1, anchor="e")
       webcam = Label(attend_frame)
       webcam.place(relx=0.05,
                    rely=0.5,
                    anchor="w",
                    width=450,
                    height=400
                    )
       cam_status = tkinter.Label(attend_frame, text="status", font=("Comic Sans MS", 20, "bold"), )
       cam_status.place(relx=0.15, rely=0.9, anchor="w", )

       std_count = tkinter.Label(attend_frame, text=f"./{total}", font=("Comic Sans MS", 20, "bold"))
       std_count.place(relx=0.96, rely=0.3, width=250, anchor="e")

       veiw_attendance = Button(attend_frame, text="View Attendance", font=("Comic Sans MS", 20, "bold"), activebackground="yellow")
       veiw_attendance.config(command=lambda: get_current_std())
       veiw_attendance.place(relx=0.96, rely=0.5, width=250, anchor="e")

       end_session = Button(attend_frame,  font=("Comic Sans MS", 20, "bold"), text="End Session", activebackground="yellow")
       end_session.config(command= lambda: (dashboard(lec_name,classname), store_to_class_rep(lec_name,classname,datestamp)))
       end_session.place(relx=0.96, rely=0.7, width=250, anchor="e")

       attend_frame.place(relwidth=1, relheight=1)

       start_attend_webcam()
   else:
       release_webcam()
       attend_frame.pack_forget()

def dashboard(lec_name, classname):
    release_webcam()
    print("Class Ended")
    #subprocess.Popen(["python", lec_name, classname])
    window.destroy()


# BASIC FUNCTIONS
def time():
    current_time = strftime('%H:%M:%S')
    clock.config(text=current_time)
    clock.config(font=("Comic Sans MS", 20, "bold"),
                             background="#111a36",
                             foreground="White")
    clock.after(1000, time)

def add_student(std_id, std_name):

    # Check if the student ID already exists in the database
    cursor.execute("SELECT * FROM credential WHERE std_id = ?", (std_id,))
    existing_student = cursor.fetchone()
    exist = 0

    if existing_student:
        print("This student ID already exists in the database.")
        exist = 1
    else:
        # Insert the new student into the database
        cursor.execute("INSERT INTO credential (std_id, std_name) VALUES (?, ?)", (std_id, std_name))
        conn.commit()
        print("Student added successfully.")
        exist = 0

    return exist

def attendance_report(class_name):
    program_path = "attendance_report.py"
    subprocess.Popen(["python",program_path,class_name])

def get_current_std():
    program_path="get_current_std.py"
    subprocess.Popen(["python", program_path])

#Temp table creation.
def create_table():
    global cursor
    cursor.execute('''
           CREATE TABLE IF NOT EXISTS attendance (
               id TEXT PRIMARY KEY,
               name TEXT NOT NULL,
               timestamp TEXT NOT NULL
           )
       ''')
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS class_report (
            id INTEGER,
            name TEXT,
            timestamp TEXT,
            class_name TEXT,
            date_stamp TEXT,
            lecName TEXT,
            startTime TEXT,
            endTime TEXT
        )
    """)
    conn.commit()

# Function to check if the student already exists in the Temp database
def student_exists(student_id):
    global cursor
    cursor.execute("SELECT * FROM attendance WHERE id = ?", (student_id,))
    return cursor.fetchone() is not None  # If row exists, return True

# Function to insert a student into the database
def add_record(student_id, student_name):
    global cursor
    if student_exists(student_id):
        print("Student already exists. Not adding.")
        return

    timestamp = datetime.now().strftime("%H:%M:%S")
    with conn:
        conn.execute("INSERT INTO attendance (id, name, timestamp) VALUES (?, ?, ?)",
                     (student_id, student_name, timestamp))
    print(f"Student {student_name} with ID {student_id} added at {timestamp}")

def store_to_class_rep( lecName, subject, startTime):
    cursor.execute("SELECT id, name, timestamp FROM attendance")
    attendance_data = cursor.fetchall()
    # Insert data into class_report
    class_name = subject  # Example class name (Modify as needed)

    date_stamp = datetime.now().strftime("%Y-%m-%d")  # Current date
    endTime = datetime.now().strftime("%H:%M:%S")

    for record in attendance_data:
        student_id, name, timestamp = record
        cursor.execute("""
            INSERT INTO class_report (id, name, timestamp, class_name, date_stamp, lecName, startTime, endTime) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (student_id, name, timestamp, class_name, date_stamp, lecName, startTime, endTime))

    # Commit changes and close connection
    print("Data Transfered and Stored Successful")

    conn.commit()
    delete_table()
    pass

# Function to delete the attendance table after exporting to CSV
def delete_table():
    global cursor
    cursor.execute("DROP TABLE IF EXISTS attendance")
    print("Temporary table 'attendance' deleted.")

def count_students():
    global cursor
    cursor.execute("SELECT COUNT(*) FROM credential")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM attendance")
    current = cursor.fetchone()[0]
    return current, total



class_session(sys.argv[1],sys.argv[2], True)

time()
window.mainloop()
release_webcam()
conn.close()