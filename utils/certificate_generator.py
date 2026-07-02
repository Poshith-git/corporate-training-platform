"""
Generates a simple PDF certificate of completion using reportlab.
"""

import os
import uuid
from datetime import datetime

from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas


def generate_certificate(employee_name, course_title, certificate_folder):
    os.makedirs(certificate_folder, exist_ok=True)

    filename = f"certificate_{uuid.uuid4().hex}.pdf"
    filepath = os.path.join(certificate_folder, filename)

    page_size = landscape(A4)
    c = canvas.Canvas(filepath, pagesize=page_size)
    width, height = page_size

    # Border
    c.setStrokeColor(HexColor("#2c3e50"))
    c.setLineWidth(4)
    c.rect(1 * cm, 1 * cm, width - 2 * cm, height - 2 * cm)

    # Title
    c.setFont("Helvetica-Bold", 34)
    c.setFillColor(HexColor("#2c3e50"))
    c.drawCentredString(width / 2, height - 4 * cm, "Certificate of Completion")

    # Subtitle
    c.setFont("Helvetica", 16)
    c.setFillColor(HexColor("#555555"))
    c.drawCentredString(width / 2, height - 5.5 * cm, "This certificate is proudly presented to")

    # Employee name
    c.setFont("Helvetica-Bold", 28)
    c.setFillColor(HexColor("#1a73e8"))
    c.drawCentredString(width / 2, height - 7.2 * cm, employee_name)

    # Course info
    c.setFont("Helvetica", 16)
    c.setFillColor(HexColor("#555555"))
    c.drawCentredString(
        width / 2, height - 8.8 * cm, f"for successfully completing the course"
    )
    c.setFont("Helvetica-Bold", 18)
    c.setFillColor(HexColor("#2c3e50"))
    c.drawCentredString(width / 2, height - 9.8 * cm, course_title)

    # Date
    c.setFont("Helvetica", 12)
    c.setFillColor(HexColor("#777777"))
    date_str = datetime.utcnow().strftime("%B %d, %Y")
    c.drawCentredString(width / 2, 3 * cm, f"Issued on {date_str}")

    c.showPage()
    c.save()

    return os.path.join("certificates", filename).replace("\\", "/")
