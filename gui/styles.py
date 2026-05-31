"""
styles.py — Application-wide QSS stylesheet.
Dark forensic theme: deep navy + electric cyan accents.
"""

STYLESHEET = """
/* ─── Global ─────────────────────────────────────────── */
* {
    font-family: 'Consolas', 'Courier New', monospace;
    color: #E0EAF4;
    outline: none;
}

QMainWindow, QDialog, QWidget {
    background-color: #0D1117;
}

/* ─── Splash / Header ────────────────────────────────── */
#splashHeader {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #0D1117,
        stop:0.4 #0F2333,
        stop:1 #0D1117
    );
    border-bottom: 1px solid #00D4FF;
}

#appTitle {
    font-size: 22px;
    font-weight: bold;
    color: #00D4FF;
    letter-spacing: 3px;
}

#appSubtitle {
    font-size: 11px;
    color: #5A8FA8;
    letter-spacing: 2px;
}

#developerBadge {
    font-size: 10px;
    color: #00FFB2;
    letter-spacing: 1px;
    padding: 2px 10px;
    border: 1px solid #00FFB2;
    border-radius: 3px;
}

/* ─── Tab Widget ─────────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #1C2E3D;
    background: #0D1117;
}

QTabBar::tab {
    background: #111820;
    color: #4A7A94;
    padding: 8px 20px;
    border: 1px solid #1C2E3D;
    border-bottom: none;
    font-size: 11px;
    letter-spacing: 1px;
}

QTabBar::tab:selected {
    background: #0D1117;
    color: #00D4FF;
    border-top: 2px solid #00D4FF;
}

QTabBar::tab:hover:!selected {
    color: #7AC5E0;
    background: #131C27;
}

/* ─── Buttons ────────────────────────────────────────── */
QPushButton {
    background: transparent;
    color: #00D4FF;
    border: 1px solid #00D4FF;
    padding: 7px 18px;
    font-size: 11px;
    letter-spacing: 1px;
    border-radius: 2px;
}

QPushButton:hover {
    background: rgba(0, 212, 255, 0.12);
    color: #FFFFFF;
}

QPushButton:pressed {
    background: rgba(0, 212, 255, 0.25);
}

QPushButton:disabled {
    color: #2A4A5A;
    border-color: #1C3040;
}

QPushButton#runButton {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #004D66, stop:1 #006680);
    color: #00FFD4;
    border: 1px solid #00D4FF;
    font-size: 13px;
    padding: 10px 30px;
    font-weight: bold;
    letter-spacing: 2px;
}

QPushButton#runButton:hover {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #006680, stop:1 #0088A8);
}

QPushButton#runButton:disabled {
    background: #111820;
    color: #2A5060;
    border-color: #1C3040;
}

QPushButton#exportBtn {
    background: transparent;
    color: #00FFB2;
    border: 1px solid #00FFB2;
}

QPushButton#exportBtn:hover {
    background: rgba(0, 255, 178, 0.10);
}

/* ─── Labels ─────────────────────────────────────────── */
QLabel {
    background: transparent;
}

QLabel#sectionLabel {
    color: #00D4FF;
    font-size: 10px;
    letter-spacing: 2px;
    padding: 2px 0px;
    border-bottom: 1px solid #1C3040;
}

QLabel#statusLabel {
    color: #00FFB2;
    font-size: 10px;
    letter-spacing: 1px;
}

QLabel#imagePanel {
    background: #080E14;
    border: 1px solid #1C2E3D;
    color: #2A4A5A;
    font-size: 11px;
}

/* ─── Progress Bar ───────────────────────────────────── */
QProgressBar {
    background: #080E14;
    border: 1px solid #1C2E3D;
    border-radius: 2px;
    height: 6px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #004D66, stop:1 #00D4FF);
    border-radius: 2px;
}

/* ─── Log / Text Areas ───────────────────────────────── */
QTextEdit, QPlainTextEdit {
    background: #080E14;
    border: 1px solid #1C2E3D;
    color: #7AC5E0;
    font-size: 11px;
    line-height: 1.6;
    padding: 8px;
    selection-background-color: #00D4FF;
    selection-color: #000000;
}

/* ─── Line Edits ─────────────────────────────────────── */
QLineEdit {
    background: #080E14;
    border: 1px solid #1C2E3D;
    color: #E0EAF4;
    padding: 5px 8px;
    border-radius: 2px;
}

QLineEdit:focus {
    border-color: #00D4FF;
}

/* ─── Sliders ────────────────────────────────────────── */
QSlider::groove:horizontal {
    height: 4px;
    background: #1C2E3D;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background: #00D4FF;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}

QSlider::sub-page:horizontal {
    background: #00D4FF;
    border-radius: 2px;
}

/* ─── Scroll Bars ────────────────────────────────────── */
QScrollBar:vertical {
    background: #080E14;
    width: 8px;
    border: none;
}

QScrollBar::handle:vertical {
    background: #1C3040;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #00D4FF;
}

QScrollBar::add-line, QScrollBar::sub-line {
    height: 0;
}

QScrollBar:horizontal {
    background: #080E14;
    height: 8px;
    border: none;
}

QScrollBar::handle:horizontal {
    background: #1C3040;
    border-radius: 4px;
    min-width: 30px;
}

/* ─── Group Box ──────────────────────────────────────── */
QGroupBox {
    border: 1px solid #1C2E3D;
    border-radius: 2px;
    margin-top: 14px;
    padding: 8px;
    font-size: 10px;
    color: #4A7A94;
    letter-spacing: 1px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: #00D4FF;
}

/* ─── Splitter ───────────────────────────────────────── */
QSplitter::handle {
    background: #1C2E3D;
}

QSplitter::handle:horizontal {
    width: 2px;
}

/* ─── Combo Box ──────────────────────────────────────── */
QComboBox {
    background: #080E14;
    border: 1px solid #1C2E3D;
    color: #E0EAF4;
    padding: 4px 8px;
    border-radius: 2px;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background: #111820;
    border: 1px solid #1C2E3D;
    selection-background-color: #004D66;
}

/* ─── Status Bar ─────────────────────────────────────── */
QStatusBar {
    background: #080E14;
    border-top: 1px solid #1C2E3D;
    color: #4A7A94;
    font-size: 10px;
}

/* ─── Checkboxes ─────────────────────────────────────── */
QCheckBox {
    spacing: 6px;
    font-size: 11px;
}

QCheckBox::indicator {
    width: 14px;
    height: 14px;
    border: 1px solid #1C2E3D;
    background: #080E14;
    border-radius: 2px;
}

QCheckBox::indicator:checked {
    background: #00D4FF;
    border-color: #00D4FF;
}

/* ─── Separator ──────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    color: #1C2E3D;
}
"""
