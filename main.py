import argparse
import cv2
import os
from calibration.calibration_tool import run_calibration
from perception.segmentation import detect_objects
from perception.mapping import load_calibration, pixel_to_robot
from robot.controller import run_pick_and_place

# ROBOT CONTROL:
# We define functions to connect to the robot, set it up, perform the pick-and-place sequence, and shut it down. 
# The pick-and-place sequence moves the robot to the detected object's location, activates the vacuum to pick it up, and then moves it to a predefined place location before releasing it.
# The robot control functions use the Dobot API to send commands to the robot. The pick-and-place sequence is designed to be modular, allowing it to be called with different target coordinates as needed.


def main():
    
    parser = argparse.ArgumentParser(description="Vision Guided Pick and Place System")

    subparsers = parser.add_subparsers(dest="command")

    # CALIBRATION COMMAND:
    # The calibration command allows the user to run the calibration process, which computes the homography matrix needed to map pixel coordinates from the camera to robot coordinates.
    # This step is essential for accurate pick-and-place operations.

    subparsers.add_parser("calibrate")

   
   
    # DETECTION COMMAND:
    # The detection command performs object detection based on the captured or uploaded image.
    # It accepts additional arguments for the mode (plan or execute) and filters for color and shape.
    # In "plan" mode, it only computes the target coordinates and displays them on the image. 
    # In "execute" mode, it also sends commands to the robot to perform the pick-and-place operation for each detected target.
    # The color and shape filters allow the user to specify which objects to detect based on their visual characteristics.
    # The detected targets are annotated on the image with their corresponding robot coordinates for verification.
    # The results are saved as an annotated image for review.
    # The detection process relies on the homography matrix obtained from calibration to accurately convert pixel coordinates to robot coordinates, ensuring that the robot can correctly interact with the detected objects in the physical space.
    

    
    detect_parser = subparsers.add_parser("detect")
    detect_parser.add_argument("--mode",
                               choices=["plan", "execute"],
                               required=True,
                               help="Plan: compute only | Execute: move robot")

    detect_parser.add_argument("--color",
                               default="any",
                               help="Color filter: red, green, blue, yellow, any")

    detect_parser.add_argument("--shape",
                               default="any",
                               help="Shape filter: square, circle, any")

    args = parser.parse_args()

    

    # CALIBRATION MODE:
    # If the user selects the "calibrate" command, we run the calibration process and then exit.
    
   
    if args.command == "calibrate":
        run_calibration()
        return

    
    # DETECTION MODE:
    # If the user selects the "detect" command, we first check for the existence of the calibration file, load the homography matrix, and then perform object detection based on the specified filters.
    # For each detected object, we convert its pixel coordinates to robot coordinates and print the results. If the mode is set to "execute", we also call the function to run the pick-and-place sequence for each detected target.
    # Finally, we save the annotated image with the detected targets and their corresponding robot coordinates for review.
    
    if args.command == "detect":

        # Check Calibration File Exists
        if not os.path.exists("calibration.json"):
            print("Calibration file not found! Run calibration first.")
            return

        # Load Homography Matrix
        H = load_calibration()

        #  Detect Objects with Filters
        objects, result = detect_objects("scene.png",
                                         color=args.color,
                                         shape=args.shape)

        if not objects:
            print("No objects found.")
            return

        print(f"\nDetected {len(objects)} target(s)\n")

        # Process Each Object 
        for (u, v, detected_shape) in objects:

            X, Y = pixel_to_robot(u, v, H)

            print(f"Pixel: ({u},{v})  ->  Robot: ({X:.2f},{Y:.2f})"
                  f"  | Shape: {detected_shape}  | Mode: {args.mode.upper()}")

            # Draw robot coordinate on image for visualization
            cv2.putText(result,
                        f"{X:.0f},{Y:.0f}",
                        (u + 10, v),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (255, 0, 0),
                        1)

            #Execute Mode - Run Pick and Place for Each Detected Target
            if args.mode == "execute":
                print("Executing pick and place...\n")
                run_pick_and_place((X, Y))

        # Save Annotated Image with Detected Targets and Robot Coordinates
        cv2.imwrite("annotated_result.png", result)
        print("\nAnnotated result saved as 'annotated_result.png'")

        return


if __name__ == "__main__":
    main()