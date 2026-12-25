#!/usr/bin/env python3
import sys
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

destination = sys.argv[1]
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="NoticeTitle",
    parent=styles["Title"],
    alignment=TA_LEFT,
    fontName="Helvetica-Bold",
    fontSize=19,
    leading=24,
    textColor=colors.HexColor("#1D3344"),
    spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="NoticeBody",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=10,
    leading=15,
    textColor=colors.HexColor("#35434D"),
    spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="NoticeSmall",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8,
    leading=11,
    textColor=colors.HexColor("#687780"),
))

story = [
    Paragraph("SecureVision", styles["Heading2"]),
    Paragraph("Staff Announcement", styles["NoticeTitle"]),
    Paragraph("Operations update | Internal circulation", styles["NoticeSmall"]),
    Spacer(1, 8 * mm),
    Paragraph("Legacy monitoring platform migration", styles["Heading2"]),
    Paragraph(
        "The operations team will be moving the camera monitoring service to "
        "ZoneMinder during the next maintenance window. Existing staff logins "
        "will remain in place during the transition. Please do not create new "
        "accounts unless requested by the operations lead.",
        styles["NoticeBody"],
    ),
    Paragraph("Website refresh", styles["Heading2"]),
    Paragraph(
        "We are looking for a web designer to refresh the public SecureVision "
        "website. Staff should send examples of suitable business sites to "
        "the office before the end of the month.",
        styles["NoticeBody"],
    ),
    Paragraph("Staff get-together", styles["Heading2"]),
    Paragraph(
        "A staff hangout is planned at the headquarters after the migration "
        "work is complete. The final date will be circulated by email.",
        styles["NoticeBody"],
    ),
    Spacer(1, 10 * mm),
    Table(
        [["Operations", "SecureVision Headquarters"], ["Internal notice", "Please retain for reference"]],
        colWidths=[42 * mm, 115 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF2")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1D3344")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5DC")),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]),
    ),
    Spacer(1, 8 * mm),
    Paragraph("SecureVision | Staff communications", styles["NoticeSmall"]),
]

SimpleDocTemplate(
    destination,
    pagesize=A4,
    rightMargin=22 * mm,
    leftMargin=22 * mm,
    topMargin=20 * mm,
    bottomMargin=20 * mm,
    title="SecureVision Staff Announcement",
    author="SecureVision Operations",
).build(story)
