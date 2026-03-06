# Vision-Guided Robotic Pick-and-Place System:

## Students:

* Milan Khadka, Dipen Gaihre, Udit Bhattarai, Lotus Nyaupane
* Robotics Engineering Student
* Häme University of Applied Sciences (HAMK)

---

## Course:

* Machine Vision – Final Project
* Integrated Vision-Guided Robotic Pick-and-Place System

## Project Overview

This project implements a **machine vision guided robotic pick-and-place system** using a camera and a **Dobot MG400 robot**.
The system detects objects based on **color and shape**, converts image pixel coordinates into **robot workspace coordinates**, and commands the robot to pick and place objects automatically.

The system was developed as part of the **Machine Vision course project**.

---

## System Pipeline

Camera Image → Object Detection → Pixel-to-Robot Mapping → Pick Planning → Robot Execution

1. Capture image from camera
2. Detect objects using color and shape segmentation
3. Compute object center in pixel coordinates (u, v)
4. Convert pixel coordinates to robot coordinates (X, Y) using calibration
5. Plan pick order
6. Execute robot pick-and-place sequence

---

## Project Features

* Camera-robot **workspace calibration**
* **Color-based object detection**
* **Shape detection (square and circle)**
* Pixel-to-robot **coordinate mapping**
* **Streamlit operator interface**
* Plan / Execute operation modes 
* Vision-guided robotic picking

---

## Project Structure

vision_robot_project/

calibration/
 calibration_tool.py – camera-robot calibration tool

perception/
 segmentation.py – object detection (color and shape)
 mapping.py – pixel-to-robot coordinate transformation

robot/
 controller.py – robot pick-and-place logic
 dobot_api.py – communication with Dobot MG400

app_streamlit.py – Streamlit graphical user interface
main.py – command-line interface

output_screenshots - contains picture of ui and cli

---

## Calibration Process

Before running the system, calibration must be performed.

1. Capture a calibration image from the camera.
2. Click **4–8 points** on the image.
3. Enter the corresponding **robot coordinates (X, Y)**.
4. The system computes a **homography matrix**.
5. The calibration data is saved as `calibration.json`.

This matrix is used to convert pixel coordinates to robot coordinates.

---

## Operator Workflow

### 1. Capture Image

Press **Capture / Refresh** to capture an image from the USB camera.

### 2. Detect Objects

Select optional filters:

* Color: any / red / green / blue / yellow
* Shape: any / square / circle

Press **Detect Target** to detect objects.

### 3. Plan Mode

In **Plan mode**, the system:

* Detects objects
* Computes robot coordinates
* Displays annotated image and coordinates

No robot movement occurs.

### 4. Execute Mode

In **Execute mode**, pressing **Run Pick**:

* Sends robot coordinates to the controller
* Executes pick-and-place sequence

---

## User Interface

The system provides a **Streamlit UI** designed for a factory operator.

UI features:

* Live or captured camera image
* Color and shape filters
* Plan / Execute mode toggle
* Capture image button
* Detect object button
* Run pick button
* Annotated detection overlay
* Table of computed robot coordinates
* Success and error status messages

Run the UI with:

```
streamlit run app_streamlit.py
```

---

## Technologies Used

* Python
* OpenCV
* Streamlit
* NumPy
* Dobot MG400 API

---

## Thank You.



