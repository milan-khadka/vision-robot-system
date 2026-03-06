import numpy as np
import json


# This module provides functions to load camera calibration data and convert pixel coordinates to robot coordinates using a homography matrix.
# The homography matrix (H) is typically obtained from a calibration process that maps pixel coordinates to real-world coordinates in the robot's frame of reference.
# The load_calibration function reads the homography matrix from a JSON file, while the pixel_to_robot function applies the homography transformation to convert pixel coordinates (u, v) to robot coordinates (x, y).


def load_calibration(path="calibration.json"):
    with open(path, "r") as f:
        data = json.load(f)
    return np.array(data["H"])

def pixel_to_robot(u, v, H):
    p = np.array([u, v, 1.0]).reshape(3, 1)
    pr = H @ p
    pr = pr / pr[2, 0]
    return float(pr[0, 0]), float(pr[1, 0])