"""
gui/main_window.py — Main application window.
Dark forensic theme, tabbed layout, background detection thread.
"""

import os
import sys
import datetime

import cv2
import numpy as np

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QTabWidget, QTextEdit, QProgressBar,
    QSplitter, QGroupBox, QSlider, QCheckBox, QFrame, QSizePolicy,
    QStatusBar, QSpinBox, QDoubleSpinBox, QScrollArea, QGridLayout,
    QApplication
)
from PyQt6.QtCore import Qt, QSize, QTimer, pyqtSlot
from PyQt6.QtGui  import (
    QPixmap, QImage, QFont, QColor, QPainter, QLinearGradient, QIcon
)

from gui.styles import STYLESHEET
from gui.worker import DetectionWorker


# ── tiny helpers ────────────────────────────────────────────────────────────

def ndarray_to_pixmap(img_bgr: np.ndarray, max_w: int = 600, max_h: int = 450) -> QPixmap:
    """Convert an OpenCV BGR/gray ndarray to a scaled QPixmap."""
    if img_bgr is None:
        return QPixmap()
    if len(img_bgr.shape) == 2:
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_GRAY2RGB)
    else:
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    h, w, ch = img_rgb.shape
    qimg = QImage(img_rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
    pix  = QPixmap.fromImage(qimg)
    return pix.scaled(max_w, max_h, Qt.AspectRatioMode.KeepAspectRatio,
                      Qt.TransformationMode.SmoothTransformation)


def sep() -> QFrame:
    """Horizontal separator line."""
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFrameShadow(QFrame.Shadow.Sunken)
    return f


# ── Main Window ─────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Copy-Move Forgery Detection System  ·  Developed by Sanjay")
        self.setMinimumSize(1280, 820)
        self.setStyleSheet(STYLESHEET)

        self._worker      : DetectionWorker | None = None
        self._result      : dict | None            = None
        self._image_path  : str | None             = None
        self._orig_cv_img : np.ndarray | None      = None
        self._result_cv   : np.ndarray | None      = None
        self._dywt_cv     : np.ndarray | None      = None

        self._build_ui()
        self._status("Ready — select an image to begin.", "#4A7A94")

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        root.addWidget(self._make_header())

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        root.addWidget(self.tabs, 1)

        self.tabs.addTab(self._make_detection_tab(),  "  ◈  DETECTION  ")
        self.tabs.addTab(self._make_results_tab(),    "  ◈  RESULTS  ")
        self.tabs.addTab(self._make_report_tab(),     "  ◈  REPORT  ")
        self.tabs.addTab(self._make_settings_tab(),   "  ◈  PARAMETERS  ")
        self.tabs.addTab(self._make_about_tab(),      "  ◈  ABOUT  ")

        # status bar
        sb = QStatusBar()
        self.setStatusBar(sb)
        self._status_lbl = QLabel("Idle")
        sb.addWidget(self._status_lbl)
        self._clock_lbl = QLabel()
        sb.addPermanentWidget(self._clock_lbl)
        t = QTimer(self)
        t.timeout.connect(self._tick_clock)
        t.start(1000)
        self._tick_clock()

    # ── Header ──────────────────────────────────────────────────────────────

    def _make_header(self) -> QWidget:
        hdr = QWidget()
        hdr.setObjectName("splashHeader")
        hdr.setFixedHeight(80)
        lay = QHBoxLayout(hdr)
        lay.setContentsMargins(24, 0, 24, 0)

        # left – icon block
        icon_lbl = QLabel("⬡")
        icon_lbl.setFont(QFont("Consolas", 28))
        icon_lbl.setStyleSheet("color:#00D4FF;")
        lay.addWidget(icon_lbl)
        lay.addSpacing(12)

        # centre – title stack
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        t1 = QLabel("COPY-MOVE FORGERY DETECTION SYSTEM")
        t1.setObjectName("appTitle")
        t2 = QLabel("HYBRID DyWT · SIFT · RANSAC  |  DIGITAL FORENSICS PLATFORM")
        t2.setObjectName("appSubtitle")
        title_col.addWidget(t1)
        title_col.addWidget(t2)
        lay.addLayout(title_col, 1)

        # right – developer badge
        dev = QLabel("DEVELOPED BY  SANJAY")
        dev.setObjectName("developerBadge")
        lay.addWidget(dev)

        return hdr

    # ── Detection Tab ────────────────────────────────────────────────────────

    def _make_detection_tab(self) -> QWidget:
        w   = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        # ─ Left control panel ────────────────────────────────────────────────
        ctrl = QWidget()
        ctrl.setFixedWidth(280)
        clayout = QVBoxLayout(ctrl)
        clayout.setSpacing(10)

        # image picker
        grp_img = QGroupBox("INPUT IMAGE")
        grp_img_lay = QVBoxLayout(grp_img)

        self.path_lbl = QLabel("No image selected")
        self.path_lbl.setWordWrap(True)
        self.path_lbl.setStyleSheet("color:#4A7A94; font-size:10px;")
        grp_img_lay.addWidget(self.path_lbl)

        btn_browse = QPushButton("BROWSE IMAGE …")
        btn_browse.clicked.connect(self._browse_image)
        grp_img_lay.addWidget(btn_browse)
        clayout.addWidget(grp_img)

        # run button
        self.run_btn = QPushButton("▶  RUN DETECTION")
        self.run_btn.setObjectName("runButton")
        self.run_btn.setEnabled(False)
        self.run_btn.clicked.connect(self._run_detection)
        clayout.addWidget(self.run_btn)

        self.cancel_btn = QPushButton("■  CANCEL")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self._cancel_detection)
        clayout.addWidget(self.cancel_btn)

        clayout.addWidget(sep())

        # progress
        grp_prog = QGroupBox("PIPELINE PROGRESS")
        prog_lay = QVBoxLayout(grp_prog)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        prog_lay.addWidget(self.progress_bar)

        self.step_lbl = QLabel("Waiting …")
        self.step_lbl.setObjectName("statusLabel")
        self.step_lbl.setWordWrap(True)
        prog_lay.addWidget(self.step_lbl)

        clayout.addWidget(grp_prog)

        # verdict badge
        self.verdict_lbl = QLabel("")
        self.verdict_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.verdict_lbl.setFixedHeight(50)
        self.verdict_lbl.setStyleSheet(
            "font-size:13px; font-weight:bold; letter-spacing:2px; "
            "border:1px solid #1C2E3D; color:#2A4A5A;"
        )
        clayout.addWidget(self.verdict_lbl)

        clayout.addStretch()

        # quick-params mini panel
        grp_qp = QGroupBox("QUICK PARAMS")
        qp_lay = QGridLayout(grp_qp)

        qp_lay.addWidget(QLabel("G2NN Threshold"), 0, 0)
        self.q_thresh = QDoubleSpinBox()
        self.q_thresh.setRange(0.1, 0.99)
        self.q_thresh.setSingleStep(0.05)
        self.q_thresh.setValue(0.50)
        qp_lay.addWidget(self.q_thresh, 0, 1)

        qp_lay.addWidget(QLabel("Min Matches"), 1, 0)
        self.q_minmatch = QSpinBox()
        self.q_minmatch.setRange(4, 100)
        self.q_minmatch.setValue(16)
        qp_lay.addWidget(self.q_minmatch, 1, 1)

        clayout.addWidget(grp_qp)

        lay.addWidget(ctrl)

        # ─ Centre – image panels ─────────────────────────────────────────────
        panels = QWidget()
        pnl_lay = QVBoxLayout(panels)
        pnl_lay.setSpacing(6)

        img_row = QHBoxLayout()

        self.orig_panel = self._image_panel("ORIGINAL INPUT IMAGE")
        self.dywt_panel = self._image_panel("DyWT PREPROCESSED (LL)")
        img_row.addWidget(self.orig_panel[0], 1)
        img_row.addWidget(self.dywt_panel[0], 1)
        pnl_lay.addLayout(img_row, 1)

        # live log
        log_grp = QGroupBox("PIPELINE LOG")
        log_lay = QVBoxLayout(log_grp)
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setFixedHeight(160)
        self.log_box.setFont(QFont("Consolas", 10))
        log_lay.addWidget(self.log_box)
        pnl_lay.addWidget(log_grp)

        lay.addWidget(panels, 1)

        return w

    def _image_panel(self, title: str):
        """Returns (container_widget, image_label)."""
        grp = QGroupBox(title)
        g_lay = QVBoxLayout(grp)
        lbl = QLabel("Select an image\nto preview")
        lbl.setObjectName("imagePanel")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        g_lay.addWidget(lbl)
        return grp, lbl

    # ── Results Tab ──────────────────────────────────────────────────────────

    def _make_results_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)

        lbl = QLabel("  DETECTION RESULT — TAMPERED REGION OVERLAY")
        lbl.setObjectName("sectionLabel")
        lay.addWidget(lbl)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Original
        orig_grp = QGroupBox("ORIGINAL IMAGE")
        og_lay = QVBoxLayout(orig_grp)
        self.res_orig_lbl = QLabel("Run detection first")
        self.res_orig_lbl.setObjectName("imagePanel")
        self.res_orig_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.res_orig_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        og_lay.addWidget(self.res_orig_lbl)
        splitter.addWidget(orig_grp)

        # Result
        res_grp = QGroupBox("FORGERY DETECTION OVERLAY")
        rg_lay = QVBoxLayout(res_grp)
        self.res_result_lbl = QLabel("Run detection first")
        self.res_result_lbl.setObjectName("imagePanel")
        self.res_result_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.res_result_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        rg_lay.addWidget(self.res_result_lbl)
        splitter.addWidget(res_grp)

        splitter.setSizes([640, 640])
        lay.addWidget(splitter, 1)

        # Stats row
        stats_row = QHBoxLayout()
        self.stat_labels = {}
        for key in ["Keypoints", "Candidate Pairs", "Clusters", "Matched Pairs", "Verdict"]:
            box = QGroupBox(key.upper())
            blay = QVBoxLayout(box)
            lbl2 = QLabel("—")
            lbl2.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl2.setFont(QFont("Consolas", 14))
            lbl2.setStyleSheet("color:#00D4FF;")
            blay.addWidget(lbl2)
            self.stat_labels[key] = lbl2
            stats_row.addWidget(box)

        lay.addLayout(stats_row)

        # save button
        save_btn = QPushButton("💾  SAVE RESULT IMAGE")
        save_btn.setObjectName("exportBtn")
        save_btn.clicked.connect(self._save_result_image)
        lay.addWidget(save_btn)

        return w

    # ── Report Tab ───────────────────────────────────────────────────────────

    def _make_report_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)

        hdr = QLabel("  FORENSIC DETECTION REPORT")
        hdr.setObjectName("sectionLabel")
        lay.addWidget(hdr)

        self.report_box = QTextEdit()
        self.report_box.setReadOnly(True)
        self.report_box.setFont(QFont("Consolas", 11))
        lay.addWidget(self.report_box, 1)

        btn_row = QHBoxLayout()
        for label, slot in [
            ("📄  EXPORT TXT",  self._export_txt),
            ("📑  EXPORT PDF",  self._export_pdf),
            ("🔄  REFRESH",     self._refresh_report),
        ]:
            b = QPushButton(label)
            b.setObjectName("exportBtn")
            b.clicked.connect(slot)
            btn_row.addWidget(b)
        lay.addLayout(btn_row)

        return w

    # ── Settings Tab ─────────────────────────────────────────────────────────

    def _make_settings_tab(self) -> QWidget:
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(16)

        lay.addWidget(self._section("G2NN MATCHING PARAMETERS"))

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("G2NN Threshold  (lower = stricter)"))
        self.s_thresh = QDoubleSpinBox()
        self.s_thresh.setRange(0.1, 0.99)
        self.s_thresh.setSingleStep(0.05)
        self.s_thresh.setValue(0.50)
        row1.addWidget(self.s_thresh)
        lay.addLayout(row1)

        lay.addWidget(self._section("CLUSTERING PARAMETERS"))

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Min Cluster Distance  (px)"))
        self.s_min_dist = QSpinBox()
        self.s_min_dist.setRange(5, 200)
        self.s_min_dist.setValue(30)
        row2.addWidget(self.s_min_dist)
        lay.addLayout(row2)

        row3 = QHBoxLayout()
        row3.addWidget(QLabel("Min Cluster Size"))
        self.s_min_cluster = QSpinBox()
        self.s_min_cluster.setRange(2, 50)
        self.s_min_cluster.setValue(4)
        row3.addWidget(self.s_min_cluster)
        lay.addLayout(row3)

        row4 = QHBoxLayout()
        row4.addWidget(QLabel("Min Matches per Cluster Pair"))
        self.s_min_matches = QSpinBox()
        self.s_min_matches.setRange(4, 200)
        self.s_min_matches.setValue(16)
        row4.addWidget(self.s_min_matches)
        lay.addLayout(row4)

        lay.addWidget(self._section("SIFT PARAMETERS"))

        row5 = QHBoxLayout()
        row5.addWidget(QLabel("nfeatures  (0 = unlimited)"))
        self.s_nfeatures = QSpinBox()
        self.s_nfeatures.setRange(0, 10000)
        self.s_nfeatures.setValue(0)
        row5.addWidget(self.s_nfeatures)
        lay.addLayout(row5)

        lay.addStretch()

        apply_btn = QPushButton("APPLY PARAMETERS")
        apply_btn.clicked.connect(self._sync_params)
        lay.addWidget(apply_btn)

        return w

    def _section(self, txt: str) -> QLabel:
        lbl = QLabel(txt)
        lbl.setObjectName("sectionLabel")
        return lbl

    # ── About Tab ────────────────────────────────────────────────────────────

    def _make_about_tab(self) -> QWidget:
        w   = QScrollArea()
        w.setWidgetResizable(True)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(40, 40, 40, 40)
        lay.setSpacing(16)
        lay.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("COPY-MOVE IMAGE FORGERY DETECTION SYSTEM")
        title.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        title.setStyleSheet("color:#00D4FF; letter-spacing:3px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        dev = QLabel("Developed by  ·  SANJAY  ·  Digital Forensics Research")
        dev.setStyleSheet("color:#00FFB2; font-size:12px; letter-spacing:2px;")
        dev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(dev)

        lay.addWidget(sep())

        about_text = """
<style>
  body { color:#7AC5E0; font-family:Consolas; font-size:11px; }
  h3   { color:#00D4FF; letter-spacing:2px; margin-top:14px; }
  li   { margin-bottom:4px; }
  b    { color:#E0EAF4; }
</style>

<h3>OVERVIEW</h3>
<p>This system detects <b>copy-move image forgery</b> — a common manipulation technique where
a region of an image is copied and pasted elsewhere within the same image to conceal or
fabricate content. The detection pipeline combines three complementary algorithmic stages
to achieve robust, rotation- and scale-invariant detection.</p>

<h3>DETECTION PIPELINE</h3>
<ul>
  <li><b>Stage 1 — DyWT (Discrete Wavelet Transform):</b>  The input image is decomposed into
      frequency sub-bands using a stationary Haar wavelet (pywt.swt2). The LL (low-low)
      approximation sub-band is used for pre-filtering, suppressing high-frequency noise
      while preserving structural content.</li>
  <li><b>Stage 2 — SIFT (Scale-Invariant Feature Transform):</b>  OpenCV's SIFT detector
      extracts keypoints and 128-dimensional descriptors that are invariant to scale,
      rotation, and illumination changes.</li>
  <li><b>Stage 3 — G2NN Self-Matching:</b>  A generalised 2-nearest-neighbour ratio test is
      applied to the descriptor set against itself, identifying keypoint pairs whose
      descriptors are suspiciously similar — indicative of copy-move duplication.</li>
  <li><b>Stage 4 — Agglomerative Clustering:</b>  Candidate keypoints are spatially clustered
      using hierarchical (agglomerative) clustering.  Only cluster pairs with a sufficient
      number of matched keypoints are accepted, suppressing isolated false positives.</li>
  <li><b>Stage 5 — Visualisation:</b>  Detected tampered regions are highlighted on the
      original colour image with keypoint markers and connecting lines between source and
      destination regions.</li>
</ul>

<h3>KEY PARAMETERS</h3>
<ul>
  <li><b>G2NN Threshold:</b> Ratio for nearest-neighbour distance test (default 0.50).</li>
  <li><b>Min Cluster Distance:</b> Spatial radius for merging nearby keypoints (default 30 px).</li>
  <li><b>Min Cluster Size:</b> Clusters with fewer points than this are discarded (default 4).</li>
  <li><b>Min Matches:</b> Minimum matched pairs between two clusters to flag forgery (default 16).</li>
</ul>

<h3>DEPENDENCIES</h3>
<ul>
  <li>Python 3.10+</li>
  <li>PyQt6 — GUI framework</li>
  <li>OpenCV (opencv-contrib-python) — SIFT, image I/O</li>
  <li>PyWavelets — DyWT sub-band decomposition</li>
  <li>SciPy — Euclidean distance computations</li>
  <li>NumPy — Array operations</li>
  <li>Pillow — Image utilities</li>
  <li>ReportLab — PDF report generation</li>
</ul>

<h3>OUTPUT</h3>
<p>Processed images are saved to the <b>output/</b> directory.  Forensic reports are
exportable as structured <b>TXT</b> and <b>PDF</b> documents, suitable for appendix submission
or academic publication.</p>
"""
        about_lbl = QLabel(about_text)
        about_lbl.setTextFormat(Qt.TextFormat.RichText)
        about_lbl.setWordWrap(True)
        lay.addWidget(about_lbl)

        w.setWidget(inner)
        return w

    # ── Slots & Logic ────────────────────────────────────────────────────────

    @pyqtSlot()
    def _browse_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.tif)"
        )
        if not path:
            return
        self._image_path = path
        self.path_lbl.setText(os.path.basename(path))
        self.run_btn.setEnabled(True)
        self._status(f"Image loaded: {os.path.basename(path)}", "#00FFB2")

        # show preview
        img = cv2.imread(path)
        if img is not None:
            self._orig_cv_img = img
            pix = ndarray_to_pixmap(img, 560, 400)
            self.orig_panel[1].setPixmap(pix)
            self.orig_panel[1].setText("")

    @pyqtSlot()
    def _run_detection(self):
        if not self._image_path:
            return

        self._sync_params()
        params = {
            "g2nn_threshold": self.s_thresh.value(),
            "min_distance":   self.s_min_dist.value(),
            "min_cluster_size": self.s_min_cluster.value(),
            "min_matches":    self.s_min_matches.value(),
            "nfeatures":      self.s_nfeatures.value(),
        }
        # sync quick-param widgets too
        params["g2nn_threshold"] = self.q_thresh.value()
        params["min_matches"]    = self.q_minmatch.value()

        self.run_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.log_box.clear()
        self.verdict_lbl.setText("")
        self.verdict_lbl.setStyleSheet(
            "font-size:13px; font-weight:bold; letter-spacing:2px; "
            "border:1px solid #1C2E3D; color:#2A4A5A;"
        )
        self._status("Running detection …", "#00D4FF")

        self._worker = DetectionWorker(self._image_path, params)
        self._worker.progress.connect(self._on_progress)
        self._worker.log.connect(self._on_log)
        self._worker.result.connect(self._on_result)
        self._worker.error.connect(self._on_error)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    @pyqtSlot()
    def _cancel_detection(self):
        if self._worker:
            self._worker.cancel()
            self._worker.quit()
        self._status("Detection cancelled.", "#FFB020")
        self._on_finished()

    @pyqtSlot(int, str)
    def _on_progress(self, pct: int, msg: str):
        self.progress_bar.setValue(pct)
        self.step_lbl.setText(msg)

    @pyqtSlot(str)
    def _on_log(self, line: str):
        self.log_box.append(line)
        self.log_box.verticalScrollBar().setValue(
            self.log_box.verticalScrollBar().maximum()
        )

    @pyqtSlot(dict)
    def _on_result(self, payload: dict):
        self._result    = payload
        self._result_cv = payload["result_image"]
        self._dywt_cv   = payload["dywt_image"]

        # detection tab – show dywt preview
        pix_dywt = ndarray_to_pixmap(self._dywt_cv, 560, 400)
        self.dywt_panel[1].setPixmap(pix_dywt)
        self.dywt_panel[1].setText("")

        # verdict badge
        detected = payload["forgery_detected"]
        color    = "#FF4444" if detected else "#00FFB2"
        self.verdict_lbl.setText(payload["verdict"])
        self.verdict_lbl.setStyleSheet(
            f"font-size:13px; font-weight:bold; letter-spacing:2px; "
            f"border:1px solid {color}; color:{color};"
        )

        # results tab
        pix_orig = ndarray_to_pixmap(self._orig_cv_img,  620, 440)
        pix_res  = ndarray_to_pixmap(self._result_cv,    620, 440)
        self.res_orig_lbl.setPixmap(pix_orig)
        self.res_orig_lbl.setText("")
        self.res_result_lbl.setPixmap(pix_res)
        self.res_result_lbl.setText("")

        # stats
        self.stat_labels["Keypoints"      ].setText(str(payload["keypoint_count"]))
        self.stat_labels["Candidate Pairs"].setText(str(payload["candidate_pairs"]))
        self.stat_labels["Clusters"       ].setText(str(payload["cluster_count"]))
        self.stat_labels["Matched Pairs"  ].setText(str(payload["match_count"]))
        verdict_col = "#FF4444" if detected else "#00FFB2"
        self.stat_labels["Verdict"].setText("YES" if detected else "NO")
        self.stat_labels["Verdict"].setStyleSheet(f"color:{verdict_col}; font-size:14px;")

        # report tab
        self._refresh_report()

        self._status(
            f"Done — {payload['verdict']}  |  saved → {payload['output_path']}",
            "#FF4444" if detected else "#00FFB2"
        )
        self.tabs.setCurrentIndex(1)

    @pyqtSlot(str)
    def _on_error(self, msg: str):
        self.log_box.append(f"\n[ERROR]\n{msg}")
        self._status("Error during detection — see log.", "#FF4444")

    @pyqtSlot()
    def _on_finished(self):
        self.run_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    # ── Report generation ────────────────────────────────────────────────────

    def _build_report_text(self) -> str:
        if not self._result:
            return "No detection has been run yet."
        r = self._result
        p = r["params"]
        lines = [
            "=" * 68,
            "  COPY-MOVE IMAGE FORGERY DETECTION SYSTEM",
            "  FORENSIC DETECTION REPORT",
            "  Developed by Sanjay",
            "=" * 68,
            "",
            f"  Report Generated : {datetime.datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}",
            f"  Detection Run At : {r['timestamp']}",
            "",
            "─" * 68,
            "  1. INPUT DETAILS",
            "─" * 68,
            f"  File Path        : {r['image_path']}",
            f"  Image Dimensions : {r['image_size'][0]} × {r['image_size'][1]} pixels",
            "",
            "─" * 68,
            "  2. ALGORITHM CONFIGURATION",
            "─" * 68,
            f"  Wavelet Method   : Discrete Stationary Wavelet Transform (DyWT)",
            f"  Wavelet Family   : Haar  |  Levels: 1  |  Sub-band: LL",
            f"  Feature Detector : SIFT (Scale-Invariant Feature Transform)",
            f"  SIFT nfeatures   : {p.get('nfeatures', 0)}  (0 = unlimited)",
            f"  Matching Method  : G2NN (Generalised 2-Nearest Neighbour)",
            f"  G2NN Threshold   : {p.get('g2nn_threshold', 0.50):.2f}",
            f"  Cluster Method   : Agglomerative Hierarchical Clustering",
            f"  Cluster Distance : {p.get('min_distance', 30)} px",
            f"  Min Cluster Size : {p.get('min_cluster_size', 4)}",
            f"  Min Pair Matches : {p.get('min_matches', 16)}",
            "",
            "─" * 68,
            "  3. DETECTION RESULTS",
            "─" * 68,
            f"  SIFT Keypoints Detected  : {r['keypoint_count']}",
            f"  G2NN Candidate Pairs     : {r['candidate_pairs']}",
            f"  Clusters Formed          : {r['cluster_count']}",
            f"  Confirmed Matched Pairs  : {r['match_count']}",
            "",
            f"  ▶  VERDICT  :  {r['verdict']}",
            "",
            "─" * 68,
            "  4. OUTPUT",
            "─" * 68,
            f"  Result Image Path : {r['output_path']}",
            "",
            "─" * 68,
            "  5. INTERPRETATION",
            "─" * 68,
        ]
        if r["forgery_detected"]:
            lines += [
                "  The analysis identified statistically significant clusters of",
                "  self-similar SIFT keypoints within the image.  The matched",
                "  cluster pairs exceed the minimum threshold, indicating that",
                "  one or more regions of the image have been copied and pasted",
                "  within the same image — consistent with copy-move forgery.",
                "",
                "  The overlay image highlights source and destination regions",
                "  with keypoint markers and connecting lines.",
            ]
        else:
            lines += [
                "  No statistically significant cluster pairs were found that",
                "  meet the minimum match threshold.  The image does not show",
                "  evidence of copy-move forgery under the current parameters.",
                "",
                "  Note: Very low-texture or highly compressed images may reduce",
                "  SIFT sensitivity.  Consider adjusting the G2NN threshold or",
                "  minimum match count if results are unexpected.",
            ]
        lines += [
            "",
            "=" * 68,
            "  END OF REPORT  —  Developed by Sanjay",
            "=" * 68,
        ]
        return "\n".join(lines)

    @pyqtSlot()
    def _refresh_report(self):
        self.report_box.setPlainText(self._build_report_text())

    @pyqtSlot()
    def _export_txt(self):
        if not self._result:
            self._status("Run detection first.", "#FFB020")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save TXT Report", "forensic_report.txt", "Text Files (*.txt)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._build_report_text())
            self._status(f"TXT report saved → {path}", "#00FFB2")

    @pyqtSlot()
    def _export_pdf(self):
        if not self._result:
            self._status("Run detection first.", "#FFB020")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF Report", "forensic_report.pdf", "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            from reports.pdf_generator import generate_pdf
            generate_pdf(path, self._build_report_text(), self._result)
            self._status(f"PDF report saved → {path}", "#00FFB2")
        except Exception as exc:
            self._status(f"PDF export failed: {exc}", "#FF4444")

    @pyqtSlot()
    def _save_result_image(self):
        if self._result_cv is None:
            self._status("No result image to save.", "#FFB020")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Result Image", "result.png", "Images (*.png *.jpg)"
        )
        if path:
            cv2.imwrite(path, self._result_cv)
            self._status(f"Image saved → {path}", "#00FFB2")

    # ── Utility ──────────────────────────────────────────────────────────────

    def _sync_params(self):
        """Sync settings-tab values → quick params."""
        self.q_thresh.setValue(self.s_thresh.value())
        self.q_minmatch.setValue(self.s_min_matches.value())

    def _status(self, msg: str, color: str = "#4A7A94"):
        self._status_lbl.setText(msg)
        self._status_lbl.setStyleSheet(f"color:{color};")

    def _tick_clock(self):
        self._clock_lbl.setText(
            datetime.datetime.now().strftime("  %Y-%m-%d   %H:%M:%S  ")
        )

    def closeEvent(self, event):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.quit()
            self._worker.wait(2000)
        event.accept()
