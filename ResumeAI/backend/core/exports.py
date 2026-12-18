"""PDF and DOCX downloads."""
import io
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SECTIONS = [("summary", "Summary"), ("skills", "Skills"), ("experience", "Experience"),
            ("projects", "Projects"), ("education", "Education"), ("certifications", "Certifications")]


def _safe(text):
    """Escape for ReportLab and drop characters the built-in PDF fonts cannot draw."""
    return escape(str(text).replace("₹", "Rs. ").encode("cp1252", "replace").decode("cp1252"))


def _contact(data):
    return "  |  ".join(x for x in [data.get("email"), data.get("phone"), *(data.get("links") or [])] if x)


def resume_docx(data):
    document = Document()
    for section in document.sections:
        section.top_margin = section.bottom_margin = Inches(0.6)
        section.left_margin = section.right_margin = Inches(0.7)
    document.styles["Normal"].font.size = Pt(10.5)
    document.add_heading(data.get("name") or "Resume", 0)
    document.add_paragraph(_contact(data))
    for key, title in SECTIONS:
        value = data.get(key)
        if not value:
            continue
        document.add_heading(title, 1)
        if key == "summary":
            document.add_paragraph(value)
        elif key == "skills":
            document.add_paragraph(", ".join(value))
        else:
            for line in value:
                document.add_paragraph(line, style="List Bullet")
    stream = io.BytesIO()
    document.save(stream)
    return stream.getvalue()


def _styles():
    base = getSampleStyleSheet()
    heading = ParagraphStyle("h", parent=base["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
    return base["Title"], heading, base["BodyText"]


def _build(story):
    stream = io.BytesIO()
    SimpleDocTemplate(stream, pagesize=A4, leftMargin=50, rightMargin=50, topMargin=40, bottomMargin=40).build(story)
    return stream.getvalue()


def resume_pdf(data):
    title, heading, body = _styles()
    story = [Paragraph(_safe(data.get("name") or "Resume"), title), Paragraph(_safe(_contact(data)), body)]
    for key, label in SECTIONS:
        value = data.get(key)
        if not value:
            continue
        story.append(Paragraph(label, heading))
        if key == "summary":
            story.append(Paragraph(_safe(value), body))
        elif key == "skills":
            story.append(Paragraph(_safe(", ".join(value)), body))
        else:
            story += [Paragraph(_safe(line), body, bulletText="•") for line in value]
    return _build(story)


def report_pdf(analysis, recommendations):
    title, heading, body = _styles()
    story = [Paragraph("ResumeAI analysis report", title),
             Paragraph(_safe(f"Job: {analysis.job.job_title} {analysis.job.company}"), body),
             Paragraph(_safe(f"Resume: {analysis.resume.file_name}"), body),
             Paragraph(f"ATS-style score: <b>{analysis.ats_score} / 100</b>", heading)]
    rows = [["Factor", "Points", "Why"]] + [
        [f["name"], f"{f['score']:g} / {f['max']}", Paragraph(_safe(f["detail"]), body)] for f in analysis.breakdown]
    table = Table(rows, colWidths=[110, 60, 320])
    table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]))
    story += [table, Spacer(1, 8)]
    for label, values in [("Matched skills", analysis.matching_skills), ("Missing skills", analysis.missing_skills),
                          ("Missing keywords", analysis.missing_keywords)]:
        story += [Paragraph(label, heading), Paragraph(_safe(", ".join(values) or "None"), body)]
    if recommendations:
        story.append(Paragraph("Suggestions", heading))
        story += [Paragraph(_safe(f"{r.section}: {r.suggestion}"), body, bulletText="•") for r in recommendations]
    return _build(story)
