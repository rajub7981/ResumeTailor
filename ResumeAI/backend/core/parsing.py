"""Resume text extraction and section identification (report modules 3.2 and 3.3)."""
import io
import re

from docx import Document
from pypdf import PdfReader

from .skills import find_skills


class ResumeError(ValueError):
    """A problem with the uploaded document that the user can fix."""


SECTION_HEADINGS = {
    "summary": ["summary", "professional summary", "profile", "career objective", "objective", "about me"],
    "skills": ["skills", "technical skills", "key skills", "core competencies", "skill set"],
    "experience": ["experience", "work experience", "professional experience", "internship",
                   "internships", "employment history"],
    "education": ["education", "academic details", "educational qualifications", "academics"],
    "projects": ["projects", "academic projects", "personal projects", "key projects"],
    "certifications": ["certifications", "certificates", "courses", "courses and certifications"],
    "achievements": ["achievements", "awards", "extracurricular activities", "activities",
                     "languages", "interests", "hobbies", "declaration", "personal details"],
}
_HEADING_LOOKUP = {h: key for key, values in SECTION_HEADINGS.items() for h in values}


def extract_text(data, extension):
    try:
        if extension == ".pdf":
            if not data.startswith(b"%PDF"):
                raise ResumeError("This file is not a real PDF.")
            reader = PdfReader(io.BytesIO(data))
            if len(reader.pages) > 15:
                raise ResumeError("A resume can have at most 15 pages.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            if not data.startswith(b"PK"):
                raise ResumeError("This file is not a real DOCX document.")
            document = Document(io.BytesIO(data))
            lines = [p.text for p in document.paragraphs]
            for table in document.tables:
                for row in table.rows:
                    cells = list(dict.fromkeys(c.text.strip() for c in row.cells if c.text.strip()))
                    lines.append("  ".join(cells))
            text = "\n".join(lines)
    except ResumeError:
        raise
    except Exception as exc:
        raise ResumeError("The file could not be read. It may be damaged or password protected.") from exc

    text = re.sub(r"[ \t]+", " ", text.replace("\x00", "")).strip()
    if len(text) < 80:
        raise ResumeError("Almost no text was found. If this is a scanned image, export a text-based PDF.")
    return text[:40000]


def split_sections(text):
    sections, current = {"header": []}, "header"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        key = _HEADING_LOOKUP.get(re.sub(r"[^a-z ]", "", line.lower().replace("&", "and")).strip())
        if key:
            current = key
            sections.setdefault(current, [])
            continue
        inline = re.match(r"^([A-Za-z ]{4,30}):\s*(.+)$", line)
        if current == "header" and inline and inline.group(1).lower().strip() in _HEADING_LOOKUP:
            sections.setdefault(_HEADING_LOOKUP[inline.group(1).lower().strip()], []).append(inline.group(2))
            continue
        sections.setdefault(current, []).append(line)
    return sections


def _merge_wrapped(lines):
    """Join lines that PDF extraction broke in the middle of a sentence."""
    merged = []
    for line in lines:
        is_bullet = bool(re.match(r"^\s*[•●▪\-*]\s*", line))
        clean = re.sub(r"^\s*[•●▪\-*]\s*", "", line).strip()
        if merged and not is_bullet and clean[:1].islower():
            merged[-1] += " " + clean
        elif clean:
            merged.append(clean)
    return merged


def _years_of_experience(lines):
    text = " ".join(lines).lower()
    stated = re.findall(r"(\d+(?:\.\d+)?)\+?\s*years?", text)
    if stated:
        return min(float(max(stated, key=float)), 40)
    months = re.findall(r"(\d+)\s*months?", text)
    return round(sum(map(int, months)) / 12, 1) if months else 0


def parse_resume(text):
    sections = split_sections(text)
    header = sections.get("header", [])
    email = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
    phone = re.search(r"(?<!\w)(?:\+?\d{1,3}[\s-]?)?(?:\d[\s-]?){9}\d(?!\w)", text)
    links = re.findall(r"(?:https?://)?(?:www\.)?(?:linkedin\.com|github\.com)/[\w\-/.]+", text, re.I)
    name = next((l for l in header[:3] if "@" not in l and not re.search(r"\d", l) and len(l) <= 60), "")
    body = {k: _merge_wrapped(sections.get(k, [])) for k in
            ["summary", "education", "experience", "projects", "certifications"]}
    return {
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone.group(0).strip() if phone else "",
        "links": list(dict.fromkeys(links)),
        "skills": find_skills(text),
        "skill_lines": sections.get("skills", []),
        "summary": " ".join(body["summary"]),
        "education": body["education"],
        "experience": body["experience"],
        "projects": body["projects"],
        "certifications": body["certifications"],
        "experience_years": _years_of_experience(sections.get("experience", [])),
        "sections_found": [k for k in SECTION_HEADINGS if k in sections and k != "achievements"],
        "word_count": len(text.split()),
    }
