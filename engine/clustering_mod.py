"""
engine/clustering_mod.py
Agglomerative clustering of SIFT keypoints + lookup-table construction.

Refactored from clustering1.py:
  • O(n²) TABLE is replaced by scipy's linkage-based agglomerative
    clustering — handles thousands of keypoints without memory explosion.
  • build_lookup_tables() replaces the original buildTable() + TABLE approach
    with plain Python dicts for O(1) average lookup.
  • No global state.
"""

import numpy as np
import cv2
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance  import pdist


# ── Data class ───────────────────────────────────────────────────────────────

class Cluster:
    """Lightweight cluster holding lists of (x, y) keypoint coordinates."""
    __slots__ = ("xs", "ys", "size", "centroid")

    def __init__(self, xs, ys):
        self.xs       = list(xs)
        self.ys       = list(ys)
        self.size     = len(xs)
        self.centroid = (np.mean(xs), np.mean(ys))


# ── Public API ────────────────────────────────────────────────────────────────

def cluster_keypoints(kp: list, min_distance: float = 30) -> tuple:
    """
    Group keypoints spatially using agglomerative clustering.

    Parameters
    ----------
    kp           : list of cv2.KeyPoint
    min_distance : maximum intra-cluster linkage distance in pixels

    Returns
    -------
    clusters : list of Cluster objects
    pts      : (N, 2) float array of keypoint (x, y) positions
    """
    if not kp:
        return [], np.empty((0, 2))

    pts = np.array([[k.pt[0], k.pt[1]] for k in kp], dtype=np.float32)

    if len(pts) == 1:
        return [Cluster([pts[0, 0]], [pts[0, 1]])], pts

    # condensed pairwise distances
    cond_dist = pdist(pts, metric="euclidean")
    Z         = linkage(cond_dist, method="complete")

    labels    = fcluster(Z, t=min_distance, criterion="distance")
    n_clusters = labels.max()

    clusters = []
    for c in range(1, n_clusters + 1):
        mask = (labels == c)
        c_pts = pts[mask]
        clusters.append(Cluster(c_pts[:, 0].tolist(), c_pts[:, 1].tolist()))

    return clusters, pts


def build_lookup_tables(matched_pairs: list, kp: list, img_shape: tuple) -> tuple:
    """
    Build three lookup tables from the matched keypoint pairs.

    TABLE  : (x, y) → cv2.KeyPoint  for all matched/ref coordinates
    TABLE1 : (x1, y1) → True        for "source corner" coordinates
    TABLE2 : (x2, y2) → True        for "destination corner" coordinates

    The coordinate convention mirrors the original BnW.py buildTable().

    Returns
    -------
    table, table1, table2  — all plain Python dicts
    """
    table  : dict = {}   # (x, y) → KeyPoint
    table1 : dict = {}   # (x1, y1) → bool
    table2 : dict = {}   # (x2, y2) → bool

    for kp_i, kp_j in matched_pairs:
        x_m = int(kp_i.pt[0]);  y_m = int(kp_i.pt[1])
        x_r = int(kp_j.pt[0]);  y_r = int(kp_j.pt[1])

        table[(x_m, y_m)] = kp_i
        table[(x_r, y_r)] = kp_j

        x1, y1, x2, y2 = x_r, y_m, x_m, y_r
        if x2 < x1:
            x1, y1, x2, y2 = x2, y2, x1, y1

        table1[(x1, y1)] = True
        table2[(x2, y2)] = True

    return table, table1, table2
