import os, sys
import cv2
import tkinter
from tkinter import *
from tkinter import messagebox
from time import *
from datetime import *
import csv
import sqlite3
from PIL import ImageTk, Image
import numpy as np
import subprocess, multiprocessing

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
face_img = ImageTk.PhotoImage(file = "images\\face3.jpeg")
bg_img = ImageTk.PhotoImage(file = "images\\backG.jpg")
btn_img = ImageTk.PhotoImage(file = "images\\button_login.png")
reg_img = ImageTk.PhotoImage( file="images\\btn_register.png")


window.iconphoto(True, icon_path)
window.geometry(f"{screen_width}x{screen_height}+0+0")
window.resizable(width=False, height=False)
window.title("F.R.A.S")


menu_bar=tkinter.Menu(window)

webcam = Label(window)
cam_status = Label(window)

background = tkinter.Label(window, image=bg_img)
background.place(relwidth=1, relheight=1)
login_frame = tkinter.Frame(window, bg="black" )
reg_frame = tkinter.Frame(window, bg="purple")
face_icon = tkinter.Label(window, bg="black")

running = False

cap = None  # Define a global variable for the webcam
cap_counter = 0

faceCascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
user_id=""

home_img= ImageTk.PhotoImage(file="images\\home_Icon2.jpg")
home_button= tkinter.Button(window, image=home_img, bg="dark blue", activebackground="green")
home_button.config(command=lambda : gotto_home())
home_button.place(x=10,y=10, width=50, height=50)

def gotto_home():
    subprocess.Popen(["python", "homePage.py"])
    window.destroy()


#login Gui
def login_gui(state):
    global login_frame, window
    if state:
        reg_frame.pack_forget()
        print("Student LOGIN")

        label_welcome = tkinter.Label(login_frame, font=("Comic Sans MS", 20, "bold"), text="Welcome", fg="white", bg="black")
        label_welcome.place(relx=0.5, rely=0.2 , anchor="center")
        label_username = tkinter.Label(login_frame, font=("Comic Sans MS", 14, "bold"), text="Student ID:", fg="white", bg="black")
        label_username.place(relx=0.2,rely=0.4, anchor="center")
        vcmd=(reg_frame.register(validate_input),"%P")

        entry_username = tkinter.Entry(login_frame, font=("Comic Sans MS", 14, "bold"))
        entry_username.config(validate="key", validatecommand=vcmd)
        entry_username.place(relx=0.6,rely=0.4, anchor="center")


        # Create a login button
        login_button = tkinter.Button(login_frame, image=btn_img )
        login_button.config(bg="black", height=50)
        login_button.config(command=lambda :(std_to_dash(entry_username.get(),)))
        login_button.place(relx=0.5,rely=0.8, anchor="center")



        #Don't have an account.
        create_btn = tkinter.Button(login_frame, text="Create Account", font=("Comic Sans MS", 10, "italic"), bg="black",fg="cyan")
        create_btn.config(command= lambda: reg_gui(True))
        create_btn.place(relx=0.5, rely=0.9, anchor="center")

        face_icon.config(image=face_img)
        face_icon.place(x=50, rely=0.1, width=500, height=550 )
        login_frame.place(x=530, rely=0.1, width=700, height=550)

    else:
        login_frame.place_forget()

def std_to_dash(id):
    query = "SELECT std_name FROM credential WHERE std_id = ? "
    cursor.execute(query, (id,))
    result = cursor.fetchone()
    if result is not None:
        student_name = result[0]
        print(student_name)
        subprocess.Popen(["python", "student_dash.py", id, student_name])
        window.destroy()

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
        img, detected= detect(frame, faceCascade, str(id), str(cap_counter))
        opencv_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGBA)
        captured_image = Image.fromarray(opencv_image)
        photo_image = ImageTk.PhotoImage(image=captured_image)
        webcam.photo_image = photo_image
        webcam.config(image=photo_image)
        cam_status.config(text=f"Collecting Image:{int((cap_counter/150)*100)}%")
        webcam.after(10, reg_webcam)
        cap_counter +=detected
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

def train_classifer(data_dir):
    path = [os.path.join(data_dir, f) for f in os.listdir(data_dir)]
    faces = []
    ids = []

    for image in path:
        img = Image.open(image).convert("L")
        imageNp = np.array(img, 'uint8')
        id = int(os.path.split(image)[1].split(".")[1])

        faces.append(imageNp)
        ids.append(id)

    ids = np.array(ids)
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.train(faces, ids)
    clf.write("students.yml")
    print("Images Trained")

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

def detect(img, faceCascade, id, img_id):#img_id
    color = {"blue":(255,0,0), "red":(0,0,255), "green":(0,255,0)}
    coords = draw_bounday(img, faceCascade,1.3, 5, color["green"], "FACE")
    detected = 0
    if len(coords) == 4:
        roi_img = img[coords[1]:coords[1]+coords[3], coords[0]: coords[0]+coords[2]]

        generate_dataset(roi_img, id, img_id)
        detected = 1



    return img, detected

def release_webcam():
    global cap, running, webcam
    if running:
        running = False
        cap.release()
        webcam.config(image="")

def validate_input(P):
    # Allow the input to be empty (for initial empty state) or only digits
    if P == "" or P.isdigit():
        return True
    else:
        return False

def reg_gui(state):

    if state:
        login_frame.place_forget()
        face_icon.place_forget()

        reg_frame_bg = tkinter.Label(reg_frame, image=bg_img )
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
        back_btn.config(command=lambda: login_gui(True))
        back_btn.place(relx=0.8, rely=0.75, anchor="e")

        reg_frame.pack(fill="both", expand=True)
    else:
        reg_frame.pack_forget()


def register(id, name, btn, entry1, entry2):
    global cam_status
    name = name.capitalize()
    disable_element(btn)
    disable_element(entry1)
    disable_element(entry2)

    print (f"Name :{name} & id :{id}")
    if name =="" or id=="":
        messagebox.showerror("Error", "Missing Inputs")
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

# BASIC FUNCTIONS
def clear_text(entry):
    entry.delete(0, END)

def disable_element(element):
    element.config(state=tkinter.DISABLED)

def enable_element(element):
    element.config(state=tkinter.NORMAL)


login_gui(True)

window.mainloop()
conn.close()