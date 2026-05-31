"""
engine/preprocessing.py
Loads and preprocesses the input image.
Returns both the colour (BGR) and greyscale arrays.
"""

import os
import cv2
import numpy as np


def load_and_preprocess(image_path: str):
    """
    Load an image from disk and return (color_bgr, gray).

    Raises
    ------
    FileNotFoundError  — if the path does not exist
    ValueError         — if OpenCV cannot decode the file
    """
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    color_img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if color_img is None:
        raise ValueError(
            f"OpenCV could not decode the file. "
            f"Ensure it is a valid image: {image_path}"
        )

    gray_img = cv2.cvtColor(color_img, cv2.COLOR_BGR2GRAY)
    return color_img, gray_img
