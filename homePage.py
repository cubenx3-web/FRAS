import os, sys
import cv2
import tkinter
from tkinter import *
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
home_img = ImageTk.PhotoImage(file="images\\futureBg.jpg")

window.iconphoto(True, icon_path)
window.geometry(f"{screen_width}x{screen_height}+0+0")
window.resizable(width=False, height=False)
window.title("F.R.A.S")


background = tkinter.Label(window, image=bg_img)
background.place(relwidth=1, relheight=1)
homeFrame = tkinter.Frame(window, bg="black", width= 550, height=200)
home_bg = tkinter.Label(homeFrame, image=home_img)
home_bg.place(relwidth=1, relheight=1)

###################### HOME GUI #########################################
def homepage():
    lec_btn=tkinter.Button(homeFrame,text="Lecturer", font=("Comic Sans MS", 20, "bold"))
    lec_btn.config(activebackground="yellow")
    lec_btn.config(command=lambda: lec())
    lec_btn.place(relx=0.05, rely=0.4, width=220, height=60)

    std_btn=tkinter.Button(homeFrame,text="Student", font=("Comic Sans MS", 20, "bold"))
    std_btn.config(activebackground="yellow")
    std_btn.config(command=lambda: std())
    std_btn.place(relx=0.55, rely=0.4, width=220, height=60)

    homeFrame.place(x=int((screen_width-550)/2), rely=0.3)

####################### OPEN TO LECTURER ########################################
def lec():
    subprocess.Popen(["python", "lec_login.py"])
    window.destroy()

####################### OPEN TO STUDENT ########################################
def std():
    subprocess.Popen(["python", "std_login.py"])
    window.destroy()



homepage()



window.mainloop()
conn.close()