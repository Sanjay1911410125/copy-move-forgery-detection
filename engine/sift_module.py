"""
engine/sift_module.py
Extracts SIFT keypoints and descriptors from a greyscale image.
Uses opencv-contrib-python which provides cv2.SIFT_create().
"""

import cv2
import numpy as np


def extract_sift_features(gray_img: np.ndarray, nfeatures: int = 0):
    """
    Detect and compute SIFT keypoints + descriptors.

    Parameters
    ----------
    gray_img  : uint8 greyscale ndarray
    nfeatures : maximum number of keypoints to retain (0 = unlimited)

    Returns
    -------
    kp   : list of cv2.KeyPoint
    desc : float32 ndarray  shape (N, 128),  or None if no keypoints found
    """
    try:
        sift = cv2.SIFT_create(nfeatures=nfeatures)
    except AttributeError:
        raise RuntimeError(
            "cv2.SIFT_create not found.  "
            "Install opencv-contrib-python:  pip install opencv-contrib-python"
        )

    kp, desc = sift.detectAndCompute(gray_img, None)

    if kp is None or len(kp) == 0:
        return [], None

    return list(kp), desc
