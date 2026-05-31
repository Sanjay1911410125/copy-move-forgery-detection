"""
engine/visualization.py
Draws forgery detection results onto the original colour image.
Refactored from BnW.py:  drawClusters() + drawLinesOnImage() combined
into a single function with no global state.
"""

import cv2
import numpy as np
from engine.clustering_mod import Cluster


MIN_CLUSTER_SIZE = 4     # minimum cluster size (overridden by params)
MIN_MATCHES      = 16    # minimum matches per cluster pair


def _check_cluster_pair(
    table: dict, table1: dict, table2: dict,
    c1: "Cluster", c2: "Cluster"
) -> tuple:
    """
    Count how many (source, dest) keypoint coordinate pairs exist in both
    table1 and table2 for a given cluster pair.

    Returns
    -------
    matched_kps : list of cv2.KeyPoint
    count       : int
    full_c1     : list of cv2.KeyPoint from cluster 1 coordinates
    full_c2     : list of cv2.KeyPoint from cluster 2 coordinates
    """
    matched_kps = []
    full_c1     = []
    full_c2     = []
    count       = 0

    for xi in range(c1.size):
        for xj in range(c2.size):
            x1 = int(c1.xs[xi]);  y2 = int(c1.ys[xi])
            x2 = int(c2.xs[xj]);  y1 = int(c2.ys[xj])

            if x2 < x1:
                x1, y1, x2, y2 = x2, y2, x1, y1

            kp_c1 = table.get((x1, y2))
            kp_c2 = table.get((x2, y1))
            full_c1.append(kp_c1)
            full_c2.append(kp_c2)

            if table1.get((x1, y1)) and table2.get((x2, y2)):
                if kp_c1 and kp_c1 not in matched_kps:
                    matched_kps.append(kp_c1)
                if kp_c2 and kp_c2 not in matched_kps:
                    matched_kps.append(kp_c2)
                count += 1

    return matched_kps, count, full_c1, full_c2


def draw_detection_result(
    color_img : np.ndarray,
    clusters  : list,
    table     : dict,
    table1    : dict,
    table2    : dict,
    min_cluster_size : int = MIN_CLUSTER_SIZE,
    min_matches      : int = MIN_MATCHES,
    dywt_img  : np.ndarray | None = None,
) -> tuple:
    """
    Evaluate all cluster pairs, draw keypoints and connecting lines
    on detected forgery regions.

    Parameters
    ----------
    color_img        : BGR ndarray to draw on  (will be modified in-place)
    clusters         : list of Cluster objects
    table, table1, table2 : lookup dicts from build_lookup_tables()
    min_cluster_size : minimum cluster size to participate in pair test
    min_matches      : minimum matching pairs to accept a cluster pair
    dywt_img         : (optional) DyWT colour image — used as background overlay

    Returns
    -------
    result_img   : BGR ndarray with detections drawn
    f1           : list of cv2.KeyPoint (source cluster keypoints)
    f2           : list of cv2.KeyPoint (destination cluster keypoints)
    match_count  : total matching pairs found across all cluster pairs
    """
    f1 = []
    f2 = []
    final_kps   = []
    match_count = 0

    n = len(clusters)
    for i in range(1, n - 1):
        if clusters[i].size <= min_cluster_size:
            continue
        for j in range(i + 1, n):
            _, count, c1_kps, c2_kps = _check_cluster_pair(
                table, table1, table2, clusters[i], clusters[j]
            )
            if count >= min_matches:
                match_count += count
                valid_c1 = [k for k in c1_kps if k is not None]
                valid_c2 = [k for k in c2_kps if k is not None]
                final_kps.extend(valid_c1)
                final_kps.extend(valid_c2)
                f1.extend(valid_c1)
                f2.extend(valid_c2)

    # ── Draw ──────────────────────────────────────────────────────────────────
    result_img = color_img.copy()

    if final_kps:
        # semi-transparent overlay to highlight tampered regions
        overlay = result_img.copy()
        for kp in final_kps:
            cx, cy = int(kp.pt[0]), int(kp.pt[1])
            r = max(int(kp.size * 1.5), 6)
            cv2.circle(overlay, (cx, cy), r, (0, 60, 30), -1)
        cv2.addWeighted(overlay, 0.35, result_img, 0.65, 0, result_img)

        # draw rich keypoints
        result_img = cv2.drawKeypoints(
            result_img, final_kps, None,
            color=(0, 220, 255),
            flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
        )

        # connecting lines between matching pairs
        min_len = min(len(f1), len(f2))
        for k in range(0, min_len - 1, 2):
            kp_a = f1[k]
            kp_b = f2[k]
            if kp_a is None or kp_b is None:
                continue
            pt_a = (int(kp_a.pt[0]), int(kp_a.pt[1]))
            pt_b = (int(kp_b.pt[0]), int(kp_b.pt[1]))
            cv2.line(result_img, pt_a, pt_b, (0, 255, 80), 1, cv2.LINE_AA)

        # border to flag forgery
        cv2.rectangle(result_img, (0, 0),
                      (result_img.shape[1] - 1, result_img.shape[0] - 1),
                      (0, 0, 255), 3)

        # text label
        cv2.putText(
            result_img, "FORGERY DETECTED",
            (12, result_img.shape[0] - 14),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2, cv2.LINE_AA
        )
    else:
        # no forgery
        cv2.rectangle(result_img, (0, 0),
                      (result_img.shape[1] - 1, result_img.shape[0] - 1),
                      (0, 200, 80), 2)
        cv2.putText(
            result_img, "NO FORGERY DETECTED",
            (12, result_img.shape[0] - 14),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 80), 2, cv2.LINE_AA
        )

    return result_img, f1, f2, match_count
