"""
gui/worker.py — QThread worker that executes the detection pipeline
and emits progress signals so the UI stays responsive.
"""

from PyQt6.QtCore import QThread, pyqtSignal
import traceback


class DetectionWorker(QThread):
    """
    Runs the full forgery-detection pipeline in a background thread.

    Signals
    -------
    progress(int, str)   — percentage 0-100, step description
    result(dict)         — final result payload
    error(str)           — human-readable error message
    log(str)             — line to append to the live log panel
    """

    progress = pyqtSignal(int, str)
    result   = pyqtSignal(dict)
    error    = pyqtSignal(str)
    log      = pyqtSignal(str)

    def __init__(self, image_path: str, params: dict):
        super().__init__()
        self.image_path = image_path
        self.params     = params
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    # ── helpers ────────────────────────────────────────────────────────────

    def _emit(self, pct: int, msg: str):
        if self._cancelled:
            return
        self.progress.emit(pct, msg)
        self.log.emit(f"[{pct:>3}%]  {msg}")

    # ── main entry ─────────────────────────────────────────────────────────

    def run(self):
        try:
            self._run_pipeline()
        except Exception as exc:
            tb = traceback.format_exc()
            self.error.emit(f"{type(exc).__name__}: {exc}\n\n{tb}")

    def _run_pipeline(self):
        import cv2
        import numpy as np
        import datetime
        import os

        from engine.preprocessing  import load_and_preprocess
        from engine.dywt_module     import apply_dywt_color
        from engine.sift_module     import extract_sift_features
        from engine.matching        import g2nn_match
        from engine.clustering_mod  import cluster_keypoints, build_lookup_tables
        from engine.visualization   import draw_detection_result

        # ── Step 1 ── Load ─────────────────────────────────────────────────
        self._emit(5, "Loading image …")
        color_img, gray_img = load_and_preprocess(self.image_path)
        h, w = gray_img.shape
        self.log.emit(f"         Image size: {w}×{h} px")

        if self._cancelled:
            return

        # ── Step 2 ── DyWT ─────────────────────────────────────────────────
        self._emit(18, "Applying Discrete Wavelet Transform (DyWT) …")
        dywt_color_img, dywt_gray_ll = apply_dywt_color(color_img, gray_img)
        self.log.emit("         DyWT LL sub-band extracted (Haar, level 1)")

        if self._cancelled:
            return

        # ── Step 3 ── SIFT ─────────────────────────────────────────────────
        self._emit(35, "Extracting SIFT keypoints and descriptors …")
        kp, desc = extract_sift_features(
            gray_img,
            nfeatures=self.params.get("nfeatures", 0)
        )
        self.log.emit(f"         Detected {len(kp)} keypoints")

        if desc is None or len(desc) < 4:
            self.error.emit(
                "SIFT found fewer than 4 keypoints — image may be too smooth "
                "or too small for forgery detection."
            )
            return

        if self._cancelled:
            return

        # ── Step 4 ── G2NN matching ────────────────────────────────────────
        self._emit(52, "Running G2NN self-matching …")
        threshold = self.params.get("g2nn_threshold", 0.50)
        matched_pairs = g2nn_match(kp, desc, threshold)
        self.log.emit(
            f"         G2NN threshold: {threshold:.2f}  |  "
            f"candidate pairs: {len(matched_pairs)}"
        )

        if self._cancelled:
            return

        # ── Step 5 ── Clustering ───────────────────────────────────────────
        self._emit(68, "Clustering matched keypoints …")
        min_dist = self.params.get("min_distance", 30)
        clusters, xy_pts = cluster_keypoints(kp, min_dist)
        table, table1, table2 = build_lookup_tables(
            matched_pairs, kp, gray_img.shape
        )
        self.log.emit(
            f"         Cluster distance threshold: {min_dist}px  |  "
            f"clusters formed: {len(clusters)}"
        )

        if self._cancelled:
            return

        # ── Step 6 ── Visualise ────────────────────────────────────────────
        self._emit(84, "Drawing detection result …")
        min_cluster = self.params.get("min_cluster_size", 4)
        min_matches = self.params.get("min_matches", 16)

        result_img, f1, f2, match_count = draw_detection_result(
            color_img.copy(), clusters, table, table1, table2,
            min_cluster, min_matches, dywt_color_img
        )
        self.log.emit(f"         Matched cluster pairs contributing: {match_count}")

        # ── Step 7 ── Save output ──────────────────────────────────────────
        self._emit(94, "Saving output image …")
        ts    = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        base  = os.path.splitext(os.path.basename(self.image_path))[0]
        out_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "output"
        )
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"{base}_result_{ts}.png")
        cv2.imwrite(out_path, result_img)
        self.log.emit(f"         Output saved → {out_path}")

        # ── Done ───────────────────────────────────────────────────────────
        self._emit(100, "Detection complete.")

        forgery_detected = match_count > 0
        payload = {
            "image_path":        self.image_path,
            "output_path":       out_path,
            "result_image":      result_img,          # numpy BGR array
            "dywt_image":        dywt_color_img,      # numpy BGR array
            "keypoint_count":    len(kp),
            "candidate_pairs":   len(matched_pairs),
            "cluster_count":     len(clusters),
            "match_count":       match_count,
            "forgery_detected":  forgery_detected,
            "verdict":           "FORGERY DETECTED" if forgery_detected else "NO FORGERY DETECTED",
            "timestamp":         datetime.datetime.now().isoformat(sep=" ", timespec="seconds"),
            "params":            self.params,
            "image_size":        (w, h),
        }
        self.result.emit(payload)
