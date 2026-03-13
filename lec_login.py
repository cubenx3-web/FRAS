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


home_img= ImageTk.PhotoImage(file="images\\home_Icon2.jpg")
home_button= tkinter.Button(window, image=home_img, bg="dark blue", activebackground="green")
home_button.config(command=lambda : gotto_home())
home_button.place(x=10,y=10, width=50, height=50)


################ TAKES BACK TO HOME PAGE ###############################################
def gotto_home():
    subprocess.Popen(["python", "homePage.py"])
    window.destroy()


login_frame = tkinter.Frame(window, bg="black" )
reg_frame = tkinter.Frame(window, bg="black")

lec_name = ""
class_name = ""



################# LOGIN GUI ##############################################
def login_gui(state):
    global login_frame, window
    if state:
        print("LEC LOGIN")

        label_welcome = tkinter.Label(login_frame, font=("Comic Sans MS", 20, "bold"), text="Welcome", fg="white", bg="black")
        label_welcome.place(relx=0.5, rely=0.2 , anchor="center")
        label_username = tkinter.Label(login_frame, font=("Comic Sans MS", 14, "bold"), text="Username:", fg="white", bg="black")
        label_username.place(relx=0.2,rely=0.4, anchor="center")
        entry_username = tkinter.Entry(login_frame, font=("Comic Sans MS", 14, "bold"))
        entry_username.place(relx=0.6,rely=0.4, anchor="center")

        label_password = tkinter.Label(login_frame, text="Password:",font=("Comic Sans MS", 14, "bold"), fg="white", bg="black")
        label_password.place(relx=0.2,rely=0.5, anchor="center")
        entry_password = tkinter.Entry(login_frame, show="*",font=("Comic Sans MS", 14, "bold"),)  # Hide the password as it's typed
        entry_password.place(relx=0.6,rely=0.5, anchor="center")

        login_status = tkinter.Label(login_frame, text="invalid", font=("Comic Sans MS", 14, "bold"), fg="black", bg="black")
        login_status.place(relx=0.5, rely=0.6, anchor="center")

        # Create a login button
        login_button = tkinter.Button(login_frame, image=btn_img,command=lambda: (login(entry_username.get(), entry_password.get())) )
        login_button.config(bg="black", height=50)
        login_button.place(relx=0.5,rely=0.8, anchor="center")



        #Don't have an account.
        create_btn = tkinter.Button(login_frame, text="Create Account", font=("Comic Sans MS", 10, "italic"), bg="black",fg="cyan")
        create_btn.config(command= lambda: reg_leg_gui(True),)
        create_btn.place(relx=0.5, rely=0.9, anchor="center")



        face_icon = tkinter.Label(window, image=face_img, bg="black")
        face_icon.place(x=50, rely=0.1, width=500, height=550 )
        login_frame.place(x=530, rely=0.1, width=700, height=550)

    else:
        login_frame.place_forget()

################# LOGIN FUNCTION ##############################################
def login(lecture_name, password):

    query = "SELECT class_name FROM lecture WHERE lecture_name = ? AND password = ?"
    cursor.execute(query, (lecture_name.capitalize(), password))
    result = cursor.fetchone()
    global lec_name, class_name
    if result:
        messagebox.showinfo("Login Successful",f"{result[0]}")
        #tkinter.messagebox.showinfo("Login Successful", "Welcome to the application!")
        #class_session(result[0], True)

        lec_name = lecture_name
        class_name = result[0]

        print(f"Login ... {lec_name}....{class_name}")
        subprocess.Popen(["python","lec_dash.py",lec_name,class_name])
        window.destroy()
    else:
        print("INVALID")
        messagebox.showerror("Error", "Invalid Inputs")

################# REGISTRATION GUI ##############################################
def reg_leg_gui(state):
    if state:
        login_frame.pack_forget()
        label_welcome = tkinter.Label(reg_frame, font=("Comic Sans MS", 20, "bold"), text="Welcome", fg="white",bg="black")
        label_welcome.place(relx=0.5, rely=0.2, anchor="center")

        username_label = tkinter.Label(reg_frame,font=("Comic Sans MS", 14, "bold"), text="Username:", fg="white", bg="black")
        username_label.place(relx=0.2, rely=0.4, anchor="center" )
        username_entry = tkinter.Entry(reg_frame, font=("Comic Sans MS", 14, "bold"))
        username_entry.place(relx=0.6,rely=0.4, anchor="center")

        subject_label = tkinter.Label(reg_frame, font=("Comic Sans MS", 14, "bold"), text="Subject:", fg="white", bg="black")
        subject_label.place(relx=0.2, rely=0.5, anchor="center")
        subject_entry = tkinter.Entry(reg_frame, font=("Comic Sans MS", 14, "bold"))
        subject_entry.place(relx=0.6,rely=0.5, anchor="center")

        password_label = tkinter.Label(reg_frame, text="Password:", font=("Comic Sans MS", 14, "bold"), fg="white", bg="black")
        password_label.place(relx=0.2, rely=0.6, anchor="center")
        password_entry = tkinter.Entry(reg_frame, show="*", font=("Comic Sans MS", 14, "bold"), )
        password_entry.place(relx=0.6, rely=0.6, anchor="center")

        reg_status = tkinter.Label(reg_frame, text="Missing Input", font=("Comic Sans MS", 14, "bold"), fg="black",bg="black")
        reg_status.place(relx=0.5, rely=0.67, anchor="center")

        reg_btn = tkinter.Button(reg_frame, image=reg_img)
        reg_btn.config(bg="black", height=50)
        reg_btn.config(command=lambda: register(username_entry.get(), subject_entry.get(), password_entry.get()))
        reg_btn.place(relx=0.5, rely=0.8, anchor="center")

        login_btn = tkinter.Button(reg_frame, text="Login", font=("Comic Sans MS", 10, "italic"), bg="black", fg="cyan")
        login_btn.config(command=lambda : gotto_login())
        login_btn.place(relx=0.5, rely=0.9, anchor="center")

        reg_frame.place(x=530, rely=0.1, width=700, height=550)
    else:
        reg_frame.place_forget()

################# REGISTRATION FUNCTION ##############################################
def register(username, subj, password):
    if username == "" or subj == "" or password =="":
        print("missing Input")
        messagebox.showerror("Error", "Missing Inputs")

    elif len(password) < 6:
        print("Use a longer password")
        messagebox.showerror("Password Error", "Short Password")

    elif lec_exist(username, subj) == 1:
        messagebox.showerror("Error", "User Already Exists")

    else:
        print("Registering")
        program_path ="register_lec.py"
        subprocess.Popen(["python", program_path, username, subj, password])
        reg_frame.place_forget()
        login_gui(True)

################# CHECKS IF LEC EXISTS IN DATABASE ##############################################
def lec_exist(username, subj):
    # Connect to the database
    table_name = "lecture"
    user_exist = 0
    # Query to check if table exists
    query = "SELECT * FROM lecture"
    try:
        cursor.execute(query)
        result = cursor.fetchone()
    except:
        result = False
        user_exist=0



    # Check the result
    if result:
        print(f"Table '{table_name}' exists in the database.")
        cursor.execute("""
                SELECT * FROM lecture WHERE lecture_name = ? 
            """, (username,))

        result2 = cursor.fetchone()

        # Check the result
        if result2:
            print(f"Exists in the database.")
            user_exist = 1
        else:
            print(f"Lecture name does NOT exist in the database.")
            user_exist = 0

    else:
        user_exist = 0
    print(f"user: {user_exist}")
    return user_exist

################# FUNCTIONS TAKES USER TO LOGIN PAGE ##############################################
def gotto_login():
    login_gui(True)
    reg_frame.place_forget()


#BASIC FUNCTIONS
def clear_text(entry):
    entry.delete(0, END)

def disable_element(element):
    element.config(state=tkinter.DISABLED)




login_gui(True)

window.mainloop()
conn.close()