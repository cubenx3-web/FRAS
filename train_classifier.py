import os, sys
import numpy as np
import cv2
from PIL import ImageTk, Image

def train_classifer(data_dir):
    path = [os.path.join(data_dir, f) for f in os.listdir(data_dir)]
    faces = []
    ids = []
    print("Image Training")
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

if len(sys.argv) != 2:  # Ensure username and password are provided
    print("Usage: python train_classifier.py <folder_name>")
else:
    train_classifer(sys.argv[1])