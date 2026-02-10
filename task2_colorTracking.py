# Computer Vision Course (CSE 40535/60535)
# University of Notre Dame, Fall 2024
# ________________________________________________________________
# Adam Czajka, Andrey Kuehlkamp, September 2017 - 2024

# Here are your tasks:
#
# Task 2a:
# - Select one object that you want to track and set the RGB
#   channels to the selected ranges (found by colorSelection.py).
# - Check if HSV color space works better. Can you ignore one or two
#   channels when working in HSV color space? Why?
# - Try to track candies of different colors (blue, yellow, green).
# 
# Task 2b:
# - Adapt your code to track multiple objects of *the same* color simultaneously, 
#   and show them as separate objects in the camera stream.
#
# Task 2c:
# - Adapt your code to track multiple objects of *different* colors simultaneously,
#   and show them as separate objects in the camera stream. Make your code elegant 
#   and requiring minimum changes when the number of different objects to be detected increases.
#
# Task for students attending 60000-level course:
# - Choose another color space (e.g., LAB or YCrCb), modify colorSelection.py, select color ranges 
#   and after some experimentation say which color space was best (RGB, HSV or the additional one you selected).
#   Try to explain the reasons why the selected color space performed best. 

import cv2
import numpy as np

cam = cv2.VideoCapture(0)
USE_HSV = True

colors = {
    "blue": {
        "bgr": (
            np.array([110, 80, 70]),
            np.array([180, 150, 130]),
        ),
        "hsv": (
            np.array([90, 40, 90]),
            np.array([110, 140, 170])
        ),
        "draw": (255, 0, 0)
    },
    "yellow": {
        "bgr": (
            np.array([60, 100, 100]),
            np.array([120, 180, 220])
        ),
        "hsv": (
            np.array([16, 100, 90]),
            np.array([26, 180, 230])
        ),
        "draw": (0, 255, 255)            
    },
    "red": {
        "bgr": (
        np.array([55, 55, 95]),
        np.array([115, 120, 190])
        ),
        "hsv": (
            np.array([168, 70, 80]),
            np.array([179, 130, 180])
        ),
        "draw": (0, 0, 255)
    }
}

while (True):
    retval, img = cam.read()

    res_scale = 0.5 # rescale the input image if it's too large
    img = cv2.resize(img, (0,0), fx = res_scale, fy = res_scale)

    #######################################################
    # Use colorSelection.py to find good color ranges for your object(s):

    # Detect selected color (NOTE: OpenCV uses BGR instead of RGB)
    # This example is tuned to blue, in a relatively dark room
    if not USE_HSV:
        frame = img
    else: 
    # Uncomment this if you want to use HSV
        frame = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    #######################################################

    
    for name, data in colors.items():
        if not USE_HSV:
            lower, upper = data["bgr"]
        else:
            lower, upper = data["hsv"]
            
        mask = cv2.inRange(frame, lower, upper)
        # You may use this for debugging
        cv2.imshow("Binary image", mask)

        # Resulting binary image may have large number of small objects.
        # You may check different morphological operations to remove these unnecessary
        # elements. You may need to check your ROI defined in step 1 to
        # determine how many pixels your object may have.
        kernel = np.ones((5,5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel=kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel=kernel)
        cv2.imshow("Image after morphological operations", mask)

        # Find contours of these objects
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # We are using [-2:] to select the last two return values from the above function to make the code work with
        # both opencv3 and opencv4. This is because opencv3 provides 3 return values but opencv4 discards the first.

        # You may display the countour points if you want:
        # cv2.drawContours(img, contours, -1, (0,255,0), 3)

        # Ignore bounding boxes smaller than "minObjectSize"
        minObjectSize = 20
        
        #######################################################
        # TIP: think if the "if" statement
        # can be replaced with a "for" loop
        for contour in contours:
            if cv2.contourArea(contour) < 800:
                continue
        #######################################################
        
            # use the biggest object to draw a rectangle
            x, y, w, h = cv2.boundingRect(contour)

            #######################################################
            # TIP: you want to get bounding boxes
            # of ALL contours (not only the first one)
            #######################################################

            # Do not show very small objects
            if w > minObjectSize and h > minObjectSize:
                cv2.rectangle(img, (x, y), (x+w, y+h), data["draw"], 3)
                cv2.putText(img,            # image
                "Here's my " + name + " candy!",        # text
                (x, y-10),                  # start position
                cv2.FONT_HERSHEY_SIMPLEX,   # font
                0.7,                        # size
                data["draw"],                # BGR color
                1,                          # thickness
                cv2.LINE_AA)                # type of line

    cv2.imshow("Live WebCam", img)

    action = cv2.waitKey(1)
    if action==27:
        break
    
cam.release()
cv2.destroyAllWindows()