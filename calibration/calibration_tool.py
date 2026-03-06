import cv2
import numpy as np
import json
from datetime import datetime

'''
# Calibration Tool for Robot Arm
     Global list to store clicked points   
     This will hold the pixel coordinates of the points clicked on the image.
     We use a global variable here to allow the mouse callback function to modify it.
     Each entry in this list will be a tuple (x, y) representing the pixel coordinates of a clicked point.
     The points will be collected in the order they are clicked, and later we will ask the user to input the corresponding robot coordinates for each of these points.
     After the user has clicked on the image and entered the robot coordinates, we will use these pairs of points to compute the homography matrix that maps image coordinates to robot coordinates.
     The homography matrix will then be saved to a JSON file along with some metadata about the calibration.
     Note: The user must click on at least 4 points to compute a valid homography, and the corresponding robot coordinates must be entered for each of those points.
'''



clicked_points = []

def run_calibration(image_path="calib_image.png"):
    global clicked_points
    clicked_points = []

    img = cv2.imread(image_path)

    if img is None:
        print("Calibration image not found!")
        return

    original_h, original_w = img.shape[:2]

  
    # Display scaling (for screen fit):
   
    max_display_width = 1200
    scale = 1.0

    if original_w > max_display_width:
        scale = max_display_width / original_w
        display_img = cv2.resize(img, None, fx=scale, fy=scale)
    else:
        display_img = img.copy()

    
    # Mouse click event:
   
    def click_event(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            # Convert display coordinates back to original
            orig_x = int(x / scale)
            orig_y = int(y / scale)
            print(f"Clicked pixel (original image): ({orig_x}, {orig_y})")
            clicked_points.append([orig_x, orig_y])

    cv2.namedWindow("Calibration", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("Calibration", click_event)

    
    # Display loop:
    
    while True:
        temp = display_img.copy()

        # Draw clicked points
        for p in clicked_points:
            disp_x = int(p[0] * scale)
            disp_y = int(p[1] * scale)
            cv2.circle(temp, (disp_x, disp_y), 6, (0, 0, 255), -1)

        cv2.imshow("Calibration", temp)

        key = cv2.waitKey(1)
        if key == 27:  # ESC
            break

    cv2.destroyAllWindows()

    if len(clicked_points) < 4:
        print("Need at least 4 calibration points.")
        return

    
    # Collect robot coordinates:
   
    robot_points = []

    for i in range(len(clicked_points)):
        X = float(input(f"Enter robot X for point {i+1}: "))
        Y = float(input(f"Enter robot Y for point {i+1}: "))
        robot_points.append([X, Y])

    img_pts = np.array(clicked_points, dtype=np.float32)
    robot_pts = np.array(robot_points, dtype=np.float32)

    H, _ = cv2.findHomography(img_pts, robot_pts)

   
    # Save calibration:
   
    data = {
        "H": H.tolist(),
        "date": str(datetime.now()),
        "image_size": [original_h, original_w],
        "num_points": len(clicked_points)
    }

    with open("calibration.json", "w") as f:
        json.dump(data, f, indent=4)

    print("\nCalibration saved successfully to calibration.json")