"""Writes samples/sample_resume.pdf, a made-up resume for trying the app."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LINES = """Priya Sharma
priya.sharma@example.com | +91 90000 00000 | github.com/example-priya
Summary
Computer science student who builds web applications with Python, Django and React.
Skills
Python, Django, React, JavaScript, HTML, CSS, MySQL, Git, Data Structures, Teamwork
Experience
Web Development Intern, Example Labs, 6 months
- Built REST APIs in Django used by 120 students
- Worked on the React dashboard for attendance reports
- Wrote unit tests for the login and upload features
Projects
- Library Management System using Django and MySQL
- Weather app in React using a public REST API
Education
B.Tech in Computer Science and Engineering, Example Institute of Technology, 2027
Certifications
- Python for Everybody (online course)""".splitlines()

path = Path(__file__).resolve().parent.parent / "samples" / "sample_resume.pdf"
pdf = canvas.Canvas(str(path), pagesize=A4)
y = 800
for line in LINES:
    heading = line in {"Summary", "Skills", "Experience", "Projects", "Education", "Certifications"}
    pdf.setFont("Helvetica-Bold" if heading or y == 800 else "Helvetica", 13 if heading else 11)
    y -= 8 if heading else 0
    pdf.drawString(60, y, line)
    y -= 18
pdf.save()
print(path)
