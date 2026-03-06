import streamlit as st
import cv2
import pandas as pd
import os
import numpy as np

from perception.segmentation import detect_objects
from perception.mapping import load_calibration, pixel_to_robot
from robot.controller import run_pick_and_place

# STREAMLIT APP CONFIGURATION:
# We set up the Streamlit app with a wide layout and a title. 
# The app will allow users to capture images from a camera or upload images, detect objects based on color and shape filters, and then execute a pick-and-place sequence using the robot.
st.set_page_config(layout="wide")

st.title("Vision Guided Robot Pick and Place")


# IMAGE SOURCE:

st.subheader("Image Source")

col1, col2 = st.columns(2)

capture_btn = col1.button("Capture from Camera")

uploaded_file = col2.file_uploader(
    "Browse Image",
    type=["jpg", "png", "jpeg"]
)


# CAPTURE CAMERA IMAGE:


if capture_btn:

    cap = cv2.VideoCapture(0)

    ret, frame = cap.read()
    cap.release()

    if ret:

        cv2.imwrite("scene.png", frame)
        st.session_state["scene"] = frame

        st.success("Image captured from camera")

    else:

        st.error("Camera capture failed")


# LOAD BROWSED IMAGE:


if uploaded_file is not None:

    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, 1)

    cv2.imwrite("scene.png", img)

    st.session_state["scene"] = img

    st.success("Image loaded")


# IMAGE DISPLAY:


img_col1, img_col2 = st.columns(2)

if "scene" in st.session_state:

    img_col1.subheader("Camera / Loaded Image")
    img_col1.image(st.session_state["scene"], channels="BGR")


# MODE + FILTERS:


col1, col2, col3 = st.columns(3)

mode = col1.radio("Mode", ["Plan", "Execute"])

color = col2.selectbox(
    "Color Filter",
    ["any", "red", "green", "blue", "yellow"]
)

shape = col3.selectbox(
    "Shape Filter",
    ["any", "square", "circle"]
)


# DETECT BUTTON:


detect_btn = st.button("Detect Target")


# DETECTION


if detect_btn:

    if "scene" not in st.session_state:

        st.warning("Capture or upload image first")

    else:

        objects, result = detect_objects(
            "scene.png",
            color=color,
            shape=shape
        )

        if not objects:

            st.warning("No objects detected")

        else:

            H = load_calibration()

            targets = []
            table = []

            for i, (u, v, detected_shape) in enumerate(objects):

                X, Y = pixel_to_robot(u, v, H)

                targets.append((X, Y))

                cv2.putText(
                    result,
                    f"{X:.0f},{Y:.0f}",
                    (u+10, v),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255,0,0),
                    1
                )

                table.append({
                    "Object": i+1,
                    "Shape": detected_shape,
                    "Robot X": round(X,2),
                    "Robot Y": round(Y,2)
                })

            st.session_state["targets"] = targets

            img_col2.subheader("Detection Result")
            img_col2.image(result, channels="BGR")

            df = pd.DataFrame(table)

            st.subheader("Detected Targets")
            st.dataframe(df, use_container_width=True)

            st.success(f"{len(targets)} targets detected")


# RUN ROBOT:


run_btn = st.button(
    "Run Pick",
    disabled=(mode != "Execute")
)

if run_btn:

    if "targets" not in st.session_state:

        st.warning("Detect targets first")

    else:

        st.info("Robot executing pick sequence...")

        run_pick_and_place(st.session_state["targets"])

        st.success("Pick and place completed")