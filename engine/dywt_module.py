"""
engine/dywt_module.py
Applies the Discrete Stationary Wavelet Transform (DyWT) to the image.
Refactored from the original Dywt_color.py — unused skimage import removed,
convertarray loop replaced with fast numpy vectorisation.
"""

import cv2
import numpy as np
import pywt


# ── Internal helpers ─────────────────────────────────────────────────────────

def _perform_swt2(channel: np.ndarray) -> dict:
    """Run one-level stationary WT on a single-channel array."""
    a = pywt.swt2(channel.astype(np.float64), "haar", level=1, start_level=0)
    LL, (LH, HL, HH) = a[0]
    return {"LL": LL, "LH": LH, "HL": HL, "HH": HH}


def _clip01(arr: np.ndarray) -> np.ndarray:
    """Clip float array to [0.0, 1.0]."""
    return np.clip(arr, 0.0, 1.0)


def _to_uint8(arr: np.ndarray) -> np.ndarray:
    """Scale a float [0,1] array to uint8 [0,255] via vectorised numpy."""
    return (arr * 255.0).astype(np.uint8)


def _reconstruct_color(ll_b, ll_g, ll_r) -> np.ndarray:
    """Stack three LL sub-bands into a normalised [0,1] float colour image."""
    h, w = ll_b.shape
    img = np.zeros((h, w, 3), dtype=np.float64)
    # OpenCV channel order: B=0, G=1, R=2
    max_val = max(ll_b.max(), ll_g.max(), ll_r.max(), 1e-9)
    img[:, :, 0] = ll_b / max_val
    img[:, :, 1] = ll_g / max_val
    img[:, :, 2] = ll_r / max_val
    return img


# ── Public API ────────────────────────────────────────────────────────────────

def apply_dywt_color(color_img: np.ndarray, gray_img: np.ndarray):
    """
    Apply DyWT to the colour image (per-channel) and to the greyscale image.

    Parameters
    ----------
    color_img : BGR ndarray (uint8)
    gray_img  : greyscale ndarray (uint8)

    Returns
    -------
    dywt_color_img : uint8 BGR — the LL sub-band reconstructed as colour
    dywt_gray_ll   : float64 — greyscale LL sub-band (for SIFT preprocessing)
    """
    # colour channels (OpenCV: index 0=B, 1=G, 2=R)
    b_ch = color_img[:, :, 0].astype(np.float64)
    g_ch = color_img[:, :, 1].astype(np.float64)
    r_ch = color_img[:, :, 2].astype(np.float64)

    wt_b = _perform_swt2(b_ch)
    wt_g = _perform_swt2(g_ch)
    wt_r = _perform_swt2(r_ch)

    color_ll = _reconstruct_color(wt_b["LL"], wt_g["LL"], wt_r["LL"])
    clipped   = _clip01(color_ll)
    dywt_color_img = _to_uint8(clipped)

    # greyscale LL (used for optional SIFT preprocessing path)
    wt_gray   = _perform_swt2(gray_img.astype(np.float64))
    dywt_gray_ll = wt_gray["LL"] / 255.0   # normalised float

    return dywt_color_img, dywt_gray_ll
