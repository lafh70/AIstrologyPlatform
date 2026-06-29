"""PDF report generation with ReportLab and optional Supabase upload."""
import logging
from io import BytesIO

logger = logging.getLogger(__name__)


def generate_report(chart_data: dict, interpretation_text: str | None, user_name: str) -> BytesIO:
    """Generate PDF from chart data. Returns a seeked BytesIO buffer."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle",
        fontSize=22,
        textColor=colors.HexColor("#1F4E78"),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    ))

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5 * inch)
    story = []

    story.append(Paragraph(f"Natal Chart Report — {user_name}", styles["ReportTitle"]))
    story.append(Spacer(1, 0.2 * inch))

    birth = chart_data.get("birth_data", {})
    if birth:
        birth_rows = [
            ["Date", birth.get("date", "")],
            ["Time", f"{birth.get('time', '')} ({birth.get('timezone', '')})"],
            ["Location", f"{birth.get('city', '')} ({birth.get('coordinates', '')})"],
        ]
        birth_table = Table(birth_rows, colWidths=[1.5 * inch, 4 * inch])
        birth_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey)]))
        story.append(birth_table)
        story.append(Spacer(1, 0.3 * inch))

    planet_data = chart_data.get("planet_data", {})
    if planet_data:
        story.append(Paragraph("Planetary Positions", styles["Heading2"]))
        rows = [["Planet", "Longitude", "Retro"]]
        for name, data in planet_data.items():
            rows.append([
                name.capitalize(),
                f"{data.get('lon', 0):.2f}°",
                "R" if data.get("retrograde") else "—",
            ])
        planet_table = Table(rows, colWidths=[2 * inch, 1.5 * inch, 0.8 * inch])
        planet_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]))
        story.append(planet_table)
        story.append(Spacer(1, 0.3 * inch))

    if interpretation_text:
        story.append(Paragraph("Interpretation", styles["Heading2"]))
        story.append(Spacer(1, 0.1 * inch))
        for para in interpretation_text.split("\n\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), styles["Normal"]))
                story.append(Spacer(1, 0.1 * inch))

    doc.build(story)
    buffer.seek(0)
    return buffer


def upload_to_supabase(pdf_buffer: BytesIO, chart_id: str, user_id: str, supabase_url: str, supabase_key: str, bucket: str) -> str | None:
    """Upload PDF to Supabase Storage. Returns public URL or None if Supabase is not configured."""
    if not supabase_url or supabase_url.startswith("your_"):
        logger.info("Supabase not configured — skipping PDF upload")
        return None

    from supabase import create_client

    client = create_client(supabase_url, supabase_key)
    path = f"pdfs/{user_id}/{chart_id}.pdf"

    client.storage.from_(bucket).upload(
        path,
        pdf_buffer.getvalue(),
        file_options={"content-type": "application/pdf", "upsert": "true"},
    )

    result = client.storage.from_(bucket).get_public_url(path)
    return result
