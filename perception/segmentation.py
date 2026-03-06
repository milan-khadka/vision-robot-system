import cv2
import numpy as np

# Simple object detection based on color and shape:
'''
 This function detects objects in an image based on specified color and shape criteria.
 This is a basic implementation that detects circles and squares of specific colors.
 It can be extended to include more shapes and colors as needed.
 Parameters:
   - image_path: Path to the input image.
   - color: Color to filter by (red, green, blue, yellow, or any).
   - shape: Shape to filter by (circle, square, or any).
'''


def detect_objects(image_path, color="any", shape="any"):

    img = cv2.imread(image_path)

    if img is None:
        print("Image not found")
        return [], None

    result = img.copy()


    # Convert to HSV:
    # HSV is often better for color filtering than BGR because it separates color information (hue) from intensity (value).
    # This makes it easier to define color ranges for filtering, especially under varying lighting conditions.
    # The hue component in HSV allows us to specify colors more intuitively, while saturation and value can help filter out dull colors or shadows.

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    
    # Color filtering:
    # We define specific HSV ranges for each color we want to detect.
   

    if color == "red":

        lower1 = np.array([0, 80, 50])
        upper1 = np.array([10, 255, 255])

        lower2 = np.array([170, 80, 50])
        upper2 = np.array([180, 255, 255])

        mask = cv2.inRange(hsv, lower1, upper1) | cv2.inRange(hsv, lower2, upper2)

    elif color == "green":

        lower = np.array([40, 50, 50])
        upper = np.array([85, 255, 255])

        mask = cv2.inRange(hsv, lower, upper)

    elif color == "blue":

        lower = np.array([90, 50, 50])
        upper = np.array([130, 255, 255])

        mask = cv2.inRange(hsv, lower, upper)

    elif color == "yellow":

        lower = np.array([20, 50, 50])
        upper = np.array([35, 255, 255])

        mask = cv2.inRange(hsv, lower, upper)

    else:

        mask = cv2.inRange(hsv, (0, 40, 40), (180, 255, 255))

   
    # Noise removal:
    # Morphological operations like opening and closing are used to remove small noise and fill small holes in the detected mask. 

    kernel = np.ones((5, 5), np.uint8)
    

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    
    # Find contours:
    # Contours are curves joining all the continuous points along a boundary that have the same color or intensity.
    # In this case, we use contours to find the boundaries of the detected objects in the mask.
    # The cv2.findContours function retrieves contours from the binary mask.
    

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    objects = []

    for cnt in contours:

        area = cv2.contourArea(cnt)

        if area < 2000:
            continue

        
        # Shape detection
        # We use contour approximation to simplify the contour and determine its shape.
        # The cv2.approxPolyDP function approximates a contour shape to another shape with fewer vertices, depending on the specified precision.

        peri = cv2.arcLength(cnt, True)

        approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)

        detected_shape = "unknown"

        # square detection
        # A square will have 4 vertices in the approximated contour. We check if the number of vertices is 4 to classify it as a square.
        # For circles, we check the circularity of the contour. Circularity is calculated as (4 * π * area) / (perimeter^2). A perfect circle will have a circularity of 1, while other shapes will have lower values. We use a threshold (e.g., 0.75) to determine if the shape is close enough to a circle.

        if len(approx) == 4:
            detected_shape = "square"

        else:

            # circularity check for circle:

            perimeter = cv2.arcLength(cnt, True)

            if perimeter == 0:
                continue

            circularity = 4 * np.pi * area / (perimeter * perimeter)

            if circularity > 0.75:
                detected_shape = "circle"

        # shape filtering:
        # If the detected shape does not match the specified shape, we skip this contour and continue to the next one.

        if shape != "any" and detected_shape != shape:
            continue

        
        # Find center:
        # To find the center of the detected contour, we calculate the moments of the contour using cv2.moments. 


        M = cv2.moments(cnt)

        if M["m00"] == 0:
            continue

        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])

        objects.append((cx, cy, detected_shape))

        
        # Draw detection
        # We draw the contour of the detected object on the result image using cv2.drawContours. 
        # We also draw a circle at the center of the detected object and put text indicating the detected shape.

        cv2.drawContours(result, [cnt], -1, (0, 255, 0), 2)

        cv2.circle(result, (cx, cy), 5, (0, 0, 255), -1)

        cv2.putText(
            result,
            detected_shape,
            (cx - 20, cy - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 0, 0),
            2,
        )

    return objects, result