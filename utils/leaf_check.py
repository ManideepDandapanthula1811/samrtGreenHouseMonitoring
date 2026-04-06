import cv2
import numpy as np

def is_leaf_candidate(image_path):
    img_bgr = cv2.imread(image_path)
    if img_bgr is None:
        return False, "Image not found"

    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    lower_green = np.array([25, 40, 40])
    upper_green = np.array([85, 255, 255])

    lower_yellow = np.array([10, 40, 40])
    upper_yellow = np.array([25, 255, 255])

    mask_green = cv2.inRange(hsv, lower_green, upper_green)
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)

    combined_mask = cv2.bitwise_or(mask_green, mask_yellow)

    plant_pixels = cv2.countNonZero(combined_mask)
    total_pixels = img_bgr.shape[0] * img_bgr.shape[1]
    ratio = (plant_pixels / total_pixels) * 100

    if ratio < 5.0:
        return False, f"Not a leaf ({ratio:.2f}% plant colors)"

    return True, f"Valid leaf ({ratio:.2f}%)"