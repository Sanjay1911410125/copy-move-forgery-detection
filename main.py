"""
Copy-Move Image Forgery Detection System
=========================================
Developed by Sanjay
Entry point — launches the PyQt6 desktop GUI.
"""

import sys
import os

# Ensure the app root is in Python's module search path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    missing = []
    required = [
        ("PyQt6",        "PyQt6"),
        ("cv2",          "opencv-contrib-python"),
        ("numpy",        "numpy"),
        ("pywt",         "PyWavelets"),
        ("PIL",          "Pillow"),
        ("scipy",        "scipy"),
        ("matplotlib",   "matplotlib"),
        ("reportlab",    "reportlab"),
        ("skimage",      "scikit-image"),
    ]
    for module, pkg in required:
        try:
            __import__(module)
        except ImportError:
            missing.append(pkg)
    return missing

if __name__ == "__main__":
    missing = check_dependencies()
    if missing:
        print("=" * 60)
        print("MISSING DEPENDENCIES — install with:")
        print(f"  pip install {' '.join(missing)}")
        print("=" * 60)
        sys.exit(1)

    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from gui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Forgery Detection System")
    app.setOrganizationName("Sanjay Maheswaran Forensics")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
