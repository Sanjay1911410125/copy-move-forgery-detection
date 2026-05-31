# Copy-Move Image Forgery Detection System
### Developed by Sanjay · Digital Forensics Research

---

## Overview

A **professional desktop forensic application** that detects copy-move image forgery using a hybrid algorithm combining:

- **DyWT** — Discrete Stationary Wavelet Transform (Haar, level 1, LL sub-band)
- **SIFT** — Scale-Invariant Feature Transform feature extraction
- **G2NN** — Generalised 2-Nearest Neighbour self-matching
- **Agglomerative Clustering** — Spatial grouping of candidate keypoints

Built with **PyQt6** for a professional dark forensic GUI with background threading, live progress, and PDF/TXT report export.

---

## Project Structure

```
forgery_detection_app/
│
├── main.py                    ← Application entry point
│
├── gui/
│   ├── main_window.py         ← PyQt6 main window (all tabs)
│   ├── worker.py              ← QThread background detection worker
│   └── styles.py             ← QSS dark forensic stylesheet
│
├── engine/
│   ├── preprocessing.py       ← Image loading & validation
│   ├── dywt_module.py         ← DyWT colour & greyscale decomposition
│   ├── sift_module.py         ← SIFT keypoint/descriptor extraction
│   ├── matching.py            ← G2NN self-matching (vectorised scipy)
│   ├── clustering_mod.py      ← Agglomerative clustering (scipy linkage)
│   └── visualization.py       ← Detection overlay drawing
│
├── reports/
│   └── pdf_generator.py       ← ReportLab PDF forensic report
│
├── Input/                     ← Place input images here
├── output/                    ← Detection results saved here
│
├── requirements.txt           ← All Python dependencies
├── forgery_detection.spec     ← PyInstaller build spec (.exe)
└── README.md
```

---

## Installation

### 1. Clone / download the project

```bash
git clone https://github.com/your-repo/forgery-detection.git
cd forgery-detection
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> ⚠️ Use `opencv-contrib-python` — NOT `opencv-python` — because SIFT requires the contrib build.

---

## Running the Application

```bash
python main.py
```

The application will check all dependencies on startup and display a clear error if any are missing.

---

## Usage Guide

### Detection Tab
1. Click **BROWSE IMAGE** to select an input image (PNG, JPG, BMP, TIFF)
2. Adjust **Quick Params** (G2NN Threshold, Min Matches) if needed
3. Click **▶ RUN DETECTION** — the pipeline runs in a background thread with live progress
4. The DyWT preprocessed image appears in the right panel alongside the original

### Results Tab
- Side-by-side view of the original and detection overlay
- Statistics panel: keypoints, candidates, clusters, matched pairs, verdict
- **SAVE RESULT IMAGE** button to export the overlay

### Report Tab
- Auto-generated forensic report with algorithm details, parameters, results
- **EXPORT TXT** — structured plain-text report
- **EXPORT PDF** — formatted PDF with dark theme, images embedded

### Parameters Tab
Full control over all algorithm parameters:
| Parameter | Default | Description |
|-----------|---------|-------------|
| G2NN Threshold | 0.50 | Ratio test — lower = stricter matching |
| Min Cluster Distance | 30 px | Max intra-cluster linkage distance |
| Min Cluster Size | 4 | Clusters smaller than this are ignored |
| Min Pair Matches | 16 | Minimum matched pairs to accept a cluster pair |
| SIFT nfeatures | 0 | Max keypoints (0 = unlimited) |

---

## Building a Standalone Executable (.exe)

```bash
pip install pyinstaller
pyinstaller forgery_detection.spec
```

The output will be in `dist/ForgeryDetection/ForgeryDetection.exe`.

---

## Key Improvements Over Original BnW.py

| Area | Original | Upgraded |
|------|----------|----------|
| UI | CLI only | Professional PyQt6 GUI |
| Threading | Blocking main thread | Background QThread, live progress |
| Clustering | O(n²) Python TABLE | scipy agglomerative linkage — scalable |
| G2NN matching | Nested Python loops | Vectorised scipy cdist |
| Memory | Global mutable state | Module-level functions, no globals |
| Windows-only | `winsound`, `Input\\` path | Cross-platform |
| Error handling | None | try/except at all boundaries |
| Reporting | Text file only | PDF + TXT with images |
| Visualisation | Basic keypoints | Overlay + lines + verdict border |

---

## Academic Citation

If you use this system in published research, please cite:

```
Sanjay, "Copy-Move Image Forgery Detection System using Hybrid DyWT-SIFT-G2NN
with Agglomerative Clustering," Digital Forensics Research, 2026.
```

---

## License

For academic and research use. Contact the developer for commercial licensing.

---

*Developed by Sanjay · Copy-Move Image Forgery Detection System*
