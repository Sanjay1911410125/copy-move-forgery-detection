"""
reports/pdf_generator.py
Generates a professional PDF forensic report using ReportLab.
"""

import os
import datetime
import tempfile

import cv2
import numpy as np


def generate_pdf(output_path: str, report_text: str, result: dict):
    """
    Write a formatted PDF forensic report.

    Parameters
    ----------
    output_path : destination .pdf file path
    report_text : pre-built plain-text report string
    result      : detection result dict from DetectionWorker
    """
    from reportlab.lib.pagesizes   import A4
    from reportlab.lib.units       import cm
    from reportlab.lib.styles      import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib             import colors
    from reportlab.platypus        import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, Image as RLImage, KeepTogether
    )
    from reportlab.lib.enums       import TA_CENTER, TA_LEFT

    # ── Colour palette ────────────────────────────────────────────────────────
    NAVY   = colors.HexColor("#0D1117")
    CYAN   = colors.HexColor("#00D4FF")
    GREEN  = colors.HexColor("#00FFB2")
    RED    = colors.HexColor("#FF4444")
    SILVER = colors.HexColor("#7AC5E0")
    DARK   = colors.HexColor("#111820")
    WHITE  = colors.white

    W, H = A4
    margin = 2.0 * cm

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=margin, rightMargin=margin,
        topMargin=margin,  bottomMargin=margin,
        title="Forensic Detection Report",
        author="Sanjay Maheswaran Forensics",
        subject="Copy-Move Image Forgery Detection"
    )

    styles = getSampleStyleSheet()

    # ── Custom styles ─────────────────────────────────────────────────────────
    def _style(name, **kw) -> ParagraphStyle:
        base = styles["Normal"]
        return ParagraphStyle(name, parent=base, **kw)

    s_title  = _style("Title",  fontSize=18, textColor=CYAN,   alignment=TA_CENTER,
                       spaceAfter=4, fontName="Courier-Bold", leading=22)
    s_sub    = _style("Sub",    fontSize=10, textColor=SILVER, alignment=TA_CENTER,
                       spaceAfter=2, fontName="Courier")
    s_dev    = _style("Dev",    fontSize=9,  textColor=GREEN,  alignment=TA_CENTER,
                       spaceAfter=12, fontName="Courier")
    s_sect   = _style("Sect",   fontSize=11, textColor=CYAN,   spaceAfter=4,
                       spaceBefore=10, fontName="Courier-Bold")
    s_body   = _style("Body",   fontSize=9,  textColor=SILVER, spaceAfter=3,
                       fontName="Courier", leading=13)
    s_mono   = _style("Mono",   fontSize=8,  textColor=SILVER,
                       fontName="Courier",  leading=12)
    s_verdict_ok  = _style("Vok",  fontSize=16, textColor=GREEN,  alignment=TA_CENTER,
                            fontName="Courier-Bold", spaceAfter=6)
    s_verdict_bad = _style("Vbad", fontSize=16, textColor=RED,    alignment=TA_CENTER,
                            fontName="Courier-Bold", spaceAfter=6)

    # ── Page background callback ───────────────────────────────────────────────
    def _on_page(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, W, H, fill=True, stroke=False)
        # header bar
        canvas.setFillColor(DARK)
        canvas.rect(0, H - 1.4 * cm, W, 1.4 * cm, fill=True, stroke=False)
        # footer
        canvas.setFillColor(DARK)
        canvas.rect(0, 0, W, 1.0 * cm, fill=True, stroke=False)
        canvas.setFillColor(SILVER)
        canvas.setFont("Courier", 7)
        ts = datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
        canvas.drawString(margin, 0.35 * cm,
                          f"Copy-Move Forgery Detection System  ·  Developed by Sanjay  ·  {ts}")
        canvas.drawRightString(W - margin, 0.35 * cm, f"Page {doc.page}")
        # top cyan line
        canvas.setStrokeColor(CYAN)
        canvas.setLineWidth(1.2)
        canvas.line(0, H - 1.4 * cm, W, H - 1.4 * cm)
        canvas.restoreState()

    # ── Content ───────────────────────────────────────────────────────────────
    story = [Spacer(1, 0.5 * cm)]

    story.append(Paragraph("COPY-MOVE IMAGE FORGERY DETECTION SYSTEM", s_title))
    story.append(Paragraph("FORENSIC DETECTION REPORT", s_sub))
    story.append(Paragraph("Developed by  ·  SANJAY  ·  Digital Forensics Research", s_dev))
    story.append(HRFlowable(width="100%", thickness=1, color=CYAN))
    story.append(Spacer(1, 0.4 * cm))

    # timestamp
    ts_now = datetime.datetime.now().strftime("%Y-%m-%d   %H:%M:%S")
    story.append(Paragraph(f"Report Generated : {ts_now}", s_body))
    story.append(Paragraph(f"Detection Run At : {result.get('timestamp', '—')}", s_body))
    story.append(Spacer(1, 0.3 * cm))

    # ── Verdict ───────────────────────────────────────────────────────────────
    detected = result.get("forgery_detected", False)
    verdict  = result.get("verdict", "UNKNOWN")
    story.append(Paragraph(f"▶  {verdict}", s_verdict_bad if detected else s_verdict_ok))
    story.append(HRFlowable(width="100%", thickness=0.5, color=SILVER))
    story.append(Spacer(1, 0.3 * cm))

    # ── Section 1: Input ──────────────────────────────────────────────────────
    story.append(Paragraph("1.  INPUT DETAILS", s_sect))
    img_path = result.get("image_path", "—")
    w_px, h_px = result.get("image_size", (0, 0))
    tbl_data = [
        ["File", img_path],
        ["Dimensions", f"{w_px} × {h_px} pixels"],
    ]
    _add_table(story, tbl_data, NAVY, CYAN, SILVER)

    # ── Section 2: Algorithm ──────────────────────────────────────────────────
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("2.  ALGORITHM CONFIGURATION", s_sect))
    p = result.get("params", {})
    alg_data = [
        ["Wavelet Method",    "DyWT — Stationary Haar Wavelet Transform"],
        ["Wavelet Sub-band",  "LL (low-low approximation)"],
        ["Feature Detector",  "SIFT — Scale-Invariant Feature Transform"],
        ["SIFT nfeatures",    str(p.get("nfeatures", 0)) + "  (0 = unlimited)"],
        ["Matching Method",   "G2NN — Generalised 2-Nearest Neighbour"],
        ["G2NN Threshold",    f"{p.get('g2nn_threshold', 0.50):.2f}"],
        ["Cluster Method",    "Agglomerative Hierarchical Clustering"],
        ["Cluster Distance",  f"{p.get('min_distance', 30)} px"],
        ["Min Cluster Size",  str(p.get("min_cluster_size", 4))],
        ["Min Pair Matches",  str(p.get("min_matches", 16))],
    ]
    _add_table(story, alg_data, NAVY, CYAN, SILVER)

    # ── Section 3: Results ────────────────────────────────────────────────────
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("3.  DETECTION RESULTS", s_sect))
    res_data = [
        ["SIFT Keypoints Detected",  str(result.get("keypoint_count",  "—"))],
        ["G2NN Candidate Pairs",     str(result.get("candidate_pairs", "—"))],
        ["Clusters Formed",          str(result.get("cluster_count",   "—"))],
        ["Confirmed Matched Pairs",  str(result.get("match_count",     "—"))],
    ]
    _add_table(story, res_data, NAVY, CYAN, SILVER)

    # ── Result images ─────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("4.  OUTPUT IMAGES", s_sect))

    orig_path   = result.get("image_path")
    result_path = result.get("output_path")

    img_cells   = []
    tmp_files   = []

    for label, path, is_bgr_arr in [
        ("Original Input",   orig_path,   False),
        ("Detection Overlay", None,        True),
    ]:
        try:
            if is_bgr_arr:
                arr = result.get("result_image")
                if arr is None:
                    continue
                fd, tmp = tempfile.mkstemp(suffix=".jpg")
                os.close(fd)
                cv2.imwrite(tmp, arr, [cv2.IMWRITE_JPEG_QUALITY, 88])
                tmp_files.append(tmp)
                img_path_use = tmp
            else:
                img_path_use = path

            if img_path_use and os.path.isfile(img_path_use):
                rl_img = RLImage(img_path_use, width=7.5 * cm, height=5.5 * cm)
                img_cells.append([Paragraph(label, s_body), rl_img])
        except Exception:
            pass

    if img_cells:
        flat = []
        for row in img_cells:
            flat.append(row)
        img_tbl = Table(flat, colWidths=[3 * cm, 8 * cm])
        img_tbl.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, -1), DARK),
            ("TEXTCOLOR",   (0, 0), (0, -1),  CYAN),
            ("FONTNAME",    (0, 0), (-1, -1), "Courier"),
            ("FONTSIZE",    (0, 0), (-1, -1), 8),
            ("GRID",        (0, 0), (-1, -1), 0.4, SILVER),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [NAVY, DARK]),
            ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN",       (1, 0), (1, -1),  "CENTER"),
        ]))
        story.append(img_tbl)

    # ── Section 5: Interpretation ─────────────────────────────────────────────
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph("5.  INTERPRETATION", s_sect))
    if detected:
        body = (
            "The analysis identified statistically significant clusters of self-similar "
            "SIFT keypoints within the image.  The matched cluster pairs exceed the "
            "configured minimum threshold, indicating that one or more regions of the "
            "image have been copied and pasted within the same image, consistent with "
            "copy-move forgery manipulation.  The overlay image highlights source and "
            "destination regions using keypoint markers and connecting lines."
        )
    else:
        body = (
            "No statistically significant cluster pairs were found that meet the "
            "minimum match threshold.  The image does not exhibit evidence of copy-move "
            "forgery under the current parameter configuration.  Note that heavily "
            "compressed or low-texture images may reduce SIFT sensitivity — consider "
            "adjusting the G2NN threshold or minimum match count if results appear "
            "unexpected."
        )
    story.append(Paragraph(body, s_body))

    story.append(Spacer(1, 0.4 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=CYAN))
    story.append(Paragraph("END OF REPORT  —  Developed by Sanjay", s_dev))

    # ── Build ─────────────────────────────────────────────────────────────────
    doc.build(story, onFirstPage=_on_page, onLaterPages=_on_page)

    # clean up temp files
    for tmp in tmp_files:
        try:
            os.remove(tmp)
        except OSError:
            pass


# ── Helper ───────────────────────────────────────────────────────────────────

def _add_table(story, data, bg, header_color, text_color):
    from reportlab.platypus        import Table, TableStyle
    from reportlab.lib             import colors

    tbl = Table(data, colWidths=["35%", "65%"])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), colors.HexColor("#0F2333")),
        ("BACKGROUND",  (1, 0), (1, -1), bg),
        ("TEXTCOLOR",   (0, 0), (0, -1), header_color),
        ("TEXTCOLOR",   (1, 0), (1, -1), text_color),
        ("FONTNAME",    (0, 0), (-1, -1), "Courier"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8),
        ("GRID",        (0, 0), (-1, -1), 0.4, colors.HexColor("#1C2E3D")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1),
         [colors.HexColor("#0D1117"), colors.HexColor("#111820")]),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",  (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(tbl)
