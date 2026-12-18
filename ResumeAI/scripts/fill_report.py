"""Fills the screenshot, code and test-result placeholders of the project report PDF."""
import sys
import pymupdf

SRC, DST = sys.argv[1], sys.argv[2]
SHOTS = {"Home Page": "6.1_home", "User Registration Page": "6.2_register", "Login Page": "6.3_login",
         "Dashboard": "6.4_dashboard", "Resume Upload Page": "6.5_upload",
         "Job Description Input Page": "6.6_job_description", "Resume Analysis Results": "6.7_analysis",
         "ATS Score": "6.8_ats_score", "Missing Skills and Keywords": "6.9_missing_skills",
         "AI Resume Improvement Suggestions": "6.10_suggestions", "Tailored Resume Output": "6.11_tailored"}

CODE = """# 1. Resume text extraction (core/parsing.py)
def extract_text(data, extension):
    if extension == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        text = "\\n".join(p.extract_text() or "" for p in reader.pages)
    else:
        text = "\\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    return re.sub(r"[ \\t]+", " ", text).strip()

# 2. ATS score = sum of five explainable factors (core/matching.py)
breakdown = [_factor("Skill match", skill_fraction, 50, ...),
             _factor("Keyword coverage", keyword_fraction, 20, ...),
             _factor("Text similarity", similarity / 0.35, 10, ...),   # TF-IDF cosine
             _factor("Experience", experience, 10, ...),
             _factor("Resume structure", structure_fraction, 10, ...)]
ats_score = int(sum(f["score"] for f in breakdown) + 0.5)

# 3. Gemini API call (core/ai.py)
url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
body = {"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}}
request = urllib.request.Request(url, json.dumps(body).encode(), method="POST",
          headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY})"""

T61 = ["Created (201); hashed in MySQL", "Refused (HTTP 401)",
       "Accepted (201); 7 of 7 fields read", "Rejected (400): .txt, fake PDF, over 5 MB",
       "11 skills, 6 keywords identified", "Score 60; 8 matched, 3 missing",
       "6 suggestions (built-in rules)"]
T62 = ["2 of 2 valid uploads accepted", "7 of 7 fields correct (sample)",
       "12 of 12 expected skills found; 1 extra", "8 matched, 3 missing: all correct",
       "Score 60 in 10 of 10 runs", "Gemini not tested (no API key)",
       "Analysis ~20 ms, login ~180 ms", "10 of 10 automated tests passed"]


def merged_boxes(page):
    """Placeholder borders are drawn as thin rectangles; join touching ones into whole boxes."""
    groups = []
    for d in page.get_drawings():
        r = pymupdf.Rect(d["rect"]) + (-1, -1, 1, 1)
        touching = [g for g in groups if g.intersects(r)]
        for g in touching:
            groups.remove(g)
            r |= g
        groups.append(r)
    return [g + (1, 1, -1, -1) for g in groups if g.width > 300 and g.height > 100]


doc = pymupdf.open(SRC)
text_font = dict(fontname="helv", fontsize=7.6, color=(0, 0, 0))

for page in doc:
    rects = merged_boxes(page)
    for label, shot in SHOTS.items():
        for hit in page.search_for(f"Insert screenshot: {label}"):
            box = next((r for r in rects if r.contains(hit)), None)
            if box:
                page.draw_rect(box, color=None, fill=(1, 1, 1))
                page.insert_image(box, filename=f"docs/screenshots/{shot}.png")
                page.draw_rect(box, color=(0, 0, 0), width=0.7)
    for hit in page.search_for("Paste key source code snippets here"):
        box = next(r for r in rects if r.contains(hit))
        page.draw_rect(box, color=None, fill=(1, 1, 1))
        inner = box + (5, 4, -5, -3)
        left = page.insert_textbox(inner, CODE, fontname="cour", fontsize=6.0, lineheight=1.08)
        assert left >= 0, f"code box overflow {left}"
        page.draw_rect(box, color=(0, 0, 0), width=0.7)
    if page.search_for("Table 6.1 Testing Scenarios") or page.search_for("Table 6.2 Performance Results"):
        for table in page.find_tables().tables:
            head = table.extract()[0]
            values = T61 if head[0] == "Test Scenario" else T62 if head[0] == "Evaluation Parameter" else None
            if not values:
                continue
            col = len(head) - 1
            for row, value in zip(table.rows[1:], values):
                cell = pymupdf.Rect(row.cells[col])
                size = 7.6
                while page.insert_textbox(cell + (3, 1.5, -2, 0), value, fontsize=size, fontname="helv", color=(0, 0, 0)) < 0 and size > 5.4:
                    size -= 0.3
                    page.draw_rect(cell + (1, 1, -1, -1), color=None, fill=(1, 1, 1))
                if size <= 5.4:
                    print("tight cell:", value)
doc.save(DST, garbage=3, deflate=True)
print("saved", DST)
