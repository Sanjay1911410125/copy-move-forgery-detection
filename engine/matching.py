"""
engine/matching.py
G2NN (Generalised 2-Nearest-Neighbour) self-matching.

Refactored from BnW.py:
  • Replaced nested Python loops over Euclidean distances with
    a vectorised scipy cdist call — dramatically faster for large descriptor sets.
  • Cleaner data structures; no global state.
"""

import numpy as np
from scipy.spatial.distance import cdist
import cv2


def g2nn_match(kp: list, desc: np.ndarray, threshold: float = 0.50) -> list:
    """
    Find self-similar keypoint pairs using the G2NN ratio test.

    For each keypoint i, compute its distance to all other keypoints in
    descriptor space, sort ascending, then walk until:
        dist[j] / dist[j+1] > threshold
    All keypoints up to that index are considered a match cluster.

    Parameters
    ----------
    kp        : list of cv2.KeyPoint
    desc      : (N, 128) float32 descriptor array
    threshold : G2NN ratio threshold  (default 0.50)

    Returns
    -------
    matched_pairs : list of (kp_i, kp_j) tuples — each is a pair of
                    cv2.KeyPoint objects whose descriptors are self-similar
    """
    if desc is None or len(desc) < 2:
        return []

    N = len(desc)

    # ── vectorised pairwise distance ─────────────────────────────────────────
    dist_matrix = cdist(desc, desc, metric="euclidean")   # (N, N) float64

    matched_pairs = []

    for i in range(N):
        row = dist_matrix[i].copy()
        row[i] = np.inf                         # exclude self
        sorted_idx = np.argsort(row)
        sorted_dist = row[sorted_idx]

        # ratio test: walk until ratio breaks threshold
        cutoff = 0
        for j in range(len(sorted_dist) - 1):
            d_j   = sorted_dist[j]
            d_jp1 = sorted_dist[j + 1]
            if d_jp1 == 0:
                continue
            if d_j / d_jp1 > threshold:
                cutoff = j
                break

        if cutoff == 0:
            continue

        for j in range(cutoff + 1):
            ref_idx = sorted_idx[j]
            pair = (kp[i], kp[ref_idx])
            matched_pairs.append(pair)

    return matched_pairs
