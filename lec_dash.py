import os, sys
import cv2
import tkinter
from tkinter import *
from tkinter import filedialog, messagebox
from time import *
from datetime import *
import csv
import sqlite3
from PIL import ImageTk, Image
import numpy as np
import subprocess, multiprocessing
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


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

# Connect to the SQLite database (it will create the database if it doesn't exist)
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Create the table if it doesn't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS credential (
    std_id TEXT PRIMARY KEY,
    std_name TEXT NOT NULL
)
""")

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


menu_bar=tkinter.Menu(window)

webcam = Label(window)
cam_status = Label(window)

reg_btn = tkinter.Button(window)

reg_frame = tkinter.Frame(window,bg="#111a36")
dashboard_frame = tkinter.Frame(window,bg="#111a36")

std_id_entry=tkinter.Entry(reg_frame)
std_name_entry=tkinter.Entry(reg_frame)

bg_img = ImageTk.PhotoImage(file = "images\\backG.jpg")


cap = None  # Define a global variable for the webcam
cap_counter = 0

faceCascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")



lec_name = ""
class_name = ""
datestamp = ""


running = False

def start_reg_cam():
    global cap, running
    if not running:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        running = True
        reg_webcam()

def reg_webcam():
    global cap_counter, cam_status, reg_btn, webcam, std_id_entry, std_name_entry
    id = std_id_entry.get()
    if running:
        _, frame = cap.read()
        img, detected = detect(frame, faceCascade, str(id), str(cap_counter))
        opencv_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGBA)
        captured_image = Image.fromarray(opencv_image)
        photo_image = ImageTk.PhotoImage(image=captured_image)
        webcam.photo_image = photo_image
        webcam.config(image=photo_image)
        cam_status.config(text=f"Collecting Image:{int((cap_counter/150)*100)}%")
        webcam.after(10, reg_webcam)
        cap_counter += detected
    else:
        cam_status.config(text="status")


    if cap_counter == 150:
        release_webcam()
        cap_counter = 0
        print("image Collected")
        cam_status.config(text="Registering")
        #train_classifer(face_data)
        subprocess.Popen(["python","train_classifier.py",face_data])
        enable_element(reg_btn)
        enable_element(std_id_entry)
        enable_element(std_name_entry)
        clear_text(std_name_entry)
        clear_text(std_id_entry)

def generate_dataset(img, id, img_id):
    folder_path = "data"
    os.makedirs(folder_path,exist_ok=True)
    cv2.imwrite(f"data/user.{str(id)}.{str(img_id)}.jpg",img)

def draw_bounday(img, classifier, scaleFactor, minNeighbors, color, text):
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
    features = classifier.detectMultiScale(gray_img, scaleFactor, minNeighbors)
    cordinates = []
    for (x, y, w, h) in features:
        cv2.rectangle(img, (x,y), (x+w,y+h), color, 2)

        cv2.putText(img,text,(x, y-4), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 1, cv2.LINE_AA)
        cordinates = [x, y, w, h]

    return cordinates
###

def detect(img, faceCascade, id, img_id):#img_id
    color = {"blue":(255,0,0), "red":(0,0,255), "green":(0,255,0)}
    coords = draw_bounday(img, faceCascade,1.3, 5, color["green"], "FACE")
    detect = 0
    if len(coords) == 4:
        roi_img = img[coords[1]:coords[1]+coords[3], coords[0]: coords[0]+coords[2]]

        generate_dataset(roi_img, id, img_id)
        detect = 1



    return img, detect

def release_webcam():
    global cap, running, webcam
    if running:
        running = False
        cap.release()
        webcam.config(image="")

#REGISTATION GUI

def validate_input(P):
    # Allow the input to be empty (for initial empty state) or only digits
    if P == "" or P.isdigit():
        return True
    else:
        return False

def reg_gui(lecName, className, state):
    if state:
        dashboard_frame.pack_forget()

        reg_frame_bg = tkinter.Label(reg_frame, image=bg_img)
        reg_frame_bg.place(relwidth=1, relheight=1)

        str_head = "Student Registration"
        header_label = Label(reg_frame, text=str_head,
                             font=("Comic Sans MS", 20, "bold"),
                             background="#111a36",
                             foreground="White",
                             ).place(relx=0.5, rely=0.1, anchor="center")
        global webcam
        webcam = Label(reg_frame)
        webcam.place(relx=0.05,
                     rely=0.5,
                     anchor="w",
                     width=450,
                     height=400
                     )
        global cam_status
        cam_status = tkinter.Label(reg_frame, text="status", font=("Comic Sans MS", 20, "bold"), )
        cam_status.place(relx=0.15, rely=0.9, anchor="w", )
        global std_name_entry
        global std_id_entry

        std_id_label = Label(reg_frame, text="Student Id: ", font=("Comic Sans MS", 20, "bold"), background="#111a36",
                             foreground="white").place(relx=0.7, rely=0.4, anchor="e")

        # Create a Tkinter validation command
        vcmd = (reg_frame.register(validate_input), "%P")

        std_id_entry = tkinter.Entry(reg_frame, font=("Comic Sans MS", 20))
        std_id_entry.config(validate="key", validatecommand=vcmd)
        std_id_entry.place(relx=0.96, rely=0.4, anchor="e")
        std_name_label = Label(reg_frame, text="Student Name: ", font=("Comic Sans MS", 20, "bold"),
                               background="#111a36", foreground="white").place(relx=0.7, rely=0.5, anchor="e")
        std_name_entry = tkinter.Entry(reg_frame, font=("Comic Sans MS", 20))
        std_name_entry.place(relx=0.96, rely=0.5, anchor="e")
        global reg_btn
        reg_btn = tkinter.Button(reg_frame, activebackground="yellow", text="Register", font=("Comic Sans MS", 20))

        reg_btn.config(command=lambda: (register(std_id_entry.get(), std_name_entry.get(), reg_btn, std_name_entry, std_id_entry)))
        reg_btn.place(relx=0.96, rely=0.75, anchor="e")

        back_btn = tkinter.Button(reg_frame, activebackground="yellow", text="Back", font=("Comic Sans MS", 20))
        back_btn.config(command=lambda: dashboard(lecName,className,True))
        back_btn.place(relx=0.8, rely=0.75, anchor="e")

        reg_frame.pack(fill="both", expand=True)
    else:
        reg_frame.pack_forget()

def dashboard(lecName,className,state):
    global window
    if state:
        reg_frame.pack_forget()
        release_webcam()

        window.config(menu=menu_bar)

        instructor_label = Label(dashboard_frame, text=f"Hi, {lecName.capitalize()}", font=("Comic Sans MS", 20, "bold"), background="#111a36",fg="white", activebackground="yellow")
        instructor_label.place(relx=0.1, rely=0.05)

        dash_label = Label(dashboard_frame, text=f"{className.capitalize()}", font=("Comic Sans MS", 20, "bold"), activebackground="yellow", background="#111a36",fg="white")
        dash_label.place(relx=0.5, rely=0.05)

        class_repo_btn = tkinter.Button(dashboard_frame, text="Class Report", font=("Comic Sans MS", 20, "bold"), activebackground="yellow")
        class_repo_btn.config(command=lambda: attendance_report(className))
        class_repo_btn.place(relx=0.2, rely=0.3, width=300, height=100)

        remove_student = tkinter.Button(dashboard_frame, text="Registered Students", font=("Comic Sans MS", 20, "bold"), activebackground="yellow")
        remove_student.config(command=lambda: rem_student())
        remove_student.place(relx=0.6, rely=0.3, width=300, height=100)

        add_student = tkinter.Button(dashboard_frame, text="Add Student", font=("Comic Sans MS", 20, "bold"), activebackground="yellow")
        add_student.config(command=lambda: reg_gui(lecName, className,True))
        add_student.place(relx=0.2, rely=0.5, width=300, height=100)

        start_class = tkinter.Button(dashboard_frame, text="Start Class", font=("Comic Sans MS", 20, "bold"), activebackground="yellow")
        start_class.config(command=lambda: (get_stamp(),class_session(lecName,className)))
        start_class.place(relx=0.6, rely=0.5, width=300, height=100)

        dashboard_frame.pack(fill="both", expand=True)

def class_session(lecname,classname):
    try:
        os.system(f"python class_session.py {lecname} {classname}")
    except Exception as e:
        print(f"Error running file: {e}")
# BASIC FUNCTIONS
def clear_text(entry):
    entry.delete(0, END)

def disable_element(element):
    element.config(state=tkinter.DISABLED)

def enable_element(element):
    element.config(state=tkinter.NORMAL)



def get_stamp():
    global datestamp
    create_table()
    datestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")

def add_student(std_id, std_name):

    # Check if the student ID already exists in the database
    cursor.execute("SELECT * FROM credential WHERE std_id = ?", (std_id,))
    existing_student = cursor.fetchone()
    exist = 0

    if existing_student:
        print("This student ID already exists in the database.")
        read_all_records()
        exist = 1
    else:
        # Insert the new student into the database
        cursor.execute("INSERT INTO credential (std_id, std_name) VALUES (?, ?)", (std_id, std_name))
        conn.commit()
        print("Student added successfully.")
        exist = 0

    return exist

def attendance_report(classname):
    program_path = "attendance_report.py"
    subprocess.Popen(["python",program_path,classname])

def rem_student():
    program_path= "get_students.py"
    subprocess.Popen(["python", program_path])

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

    timestamp = datetime.now().strftime("%H:%M:%S")
    with conn:
        conn.execute("INSERT INTO attendance (id, name, timestamp) VALUES (?, ?, ?)",
                     (student_id, student_name, timestamp))
    print(f"Student {student_name} with ID {student_id} added at {timestamp}")

# Function to export the attendance data from the database to a pdf file

def export_to_pdf(filename, lecName, subject, startTime):

    try:
        cursor.execute(f"SELECT * FROM attendance")
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
    except sqlite3.Error as e:
        messagebox.showerror("Error", f"Database error: {e}")
        return
    conn.close()

    endTime = datetime.now().strftime("%H:%M:%S")

    # Define PDF filename
    pdf_filename = f"{filename}.pdf"
    c = canvas.Canvas(pdf_filename, pagesize=letter)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 800, f"{subject} by {lecName}.............[{startTime}-{endTime}] ")

    c.setFont("Helvetica", 10)

    # Draw column headers
    x_offset, y_offset = 50, 750
    for col in columns:
        c.drawString(x_offset, y_offset, col)
        x_offset += 100
    # Draw table data
    y_offset -= 20
    for row in data:
        x_offset = 50
        for item in row:
            c.drawString(x_offset, y_offset, str(item))
            x_offset += 100
        y_offset -= 20
        if y_offset < 50:
            c.showPage()
            c.setFont("Helvetica", 10)
            y_offset = 750
    c.save()
    messagebox.showinfo("Success", f"PDF saved as {pdf_filename}")
    delete_table()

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
    print("Data Transfered")

    # Print class_report table after transfer
    print("\nClass Report Table:")
    cursor.execute("SELECT * FROM class_report")
    rows = cursor.fetchall()
    for row in rows:
        print(row)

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

def read_all_records():
    # Connect to the SQLite database
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Query to select all records from the credential table
    cursor.execute("SELECT * FROM credential")

    # Fetch all rows from the result of the query
    records = cursor.fetchall()

    # Check if there are records
    if records:
        print("All records from the credential table:")
        for row in records:
            print(f"ID: {row[0]}, Name: {row[1]}")
    else:
        print("No records found in the credential table.")

    # Close the connection to the database
    conn.close()

def register(id, name, btn, entry1, entry2):
    global cam_status
    name = name.capitalize()
    disable_element(btn)
    disable_element(entry1)
    disable_element(entry2)

    print (f"Name :{name} & id :{id}")
    if name =="" or id=="":
        messagebox.showerror("Error","Missing Inputs")
        enable_element(btn)
        clear_text(entry1)
        clear_text(entry2)
        enable_element(entry1)
        enable_element(entry2)
    elif add_student(id, name) == 1:
        messagebox.showerror("Error", "Already Exists")
        enable_element(btn)
        clear_text(entry1)
        clear_text(entry2)
        enable_element(entry1)
        enable_element(entry2)
    else:
        add_student(id, name)
        start_reg_cam()

def logout():
    global lec_name, class_name
    print("Logout")
    reg_frame.pack_forget()
    dashboard_frame.pack_forget()
    release_webcam()
    subprocess.Popen(["python","lec_login.py"])
    window.destroy()




file_menu = Menu(menu_bar, tearoff=0)
file_menu.add_command(label="DashBoard", command=lambda: dashboard(lec_name,class_name,True))
file_menu.add_command(label="Logout", command=lambda: logout())
file_menu.add_separator()
file_menu.add_command(label="Exit", command=window.quit)
menu_bar.add_cascade(label="Menu", menu=file_menu)
window.config(menu=menu_bar)

if len(sys.argv) != 3:  # Ensure username and password are provided
    print("Lec Detail Error")
else:
    dashboard(sys.argv[1],sys.argv[2], True)
    lec_name = sys.argv[1]
    class_name = sys.argv[2]
time()
window.mainloop()
release_webcam()
conn.close()