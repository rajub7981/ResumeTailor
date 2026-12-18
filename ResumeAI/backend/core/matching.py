"""Job description analysis, resume matching and ATS-style scoring (modules 3.4 - 3.6).

The score is the sum of five explainable factors (100 points). It indicates
compatibility; it does not reproduce any commercial ATS."""
import re
from collections import Counter

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import find_skills, skill_terms

_FILLER = set("""ability able applicant apply applications based benefits best bonus candidate candidates
company degree description desired duties environment excellent experience experienced familiar familiarity
following fresher good great ideal including job join knowledge looking month months must nice opportunity
plus position preferred proficiency proficient qualification qualifications required requirements
responsibilities responsibility role roles skill skills strong team teams understanding using work working
year years build building develop developing developer engineer engineering intern internship write writing
like well new hands stack full need needs want seeking help day related field similar will you your our
who what are have has bachelor master btech computer science graduate graduates software maintain create
ensure use used basic sound solid across within along other various concepts tools technologies""".split())


def _stem(word):
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[: -len(suffix)]
            break
    return word[:-1] if word.endswith("e") and len(word) > 4 else word


def _words(text):
    return re.findall(r"[a-z][a-z\-]{2,}", text.lower())


def analyze_job(title, description):
    """Return (required skills, other important keywords) for a job description."""
    text = f"{title}\n{description}"
    skills = find_skills(text)
    skill_words = {w for s in skills for term in skill_terms(s) for w in _words(term)}
    counts, first_form = Counter(), {}
    for word in _words(description):
        word = word.strip("-")
        stem = _stem(word)
        if len(word) < 4 or word in _FILLER or word in ENGLISH_STOP_WORDS or word in skill_words:
            continue
        first_form.setdefault(stem, word)
        counts[stem] += 1
    return skills, [first_form[stem] for stem, _ in counts.most_common(12)]


def _similarity(a, b):
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True).fit_transform([a, b])
    except ValueError:
        return 0.0
    return float(cosine_similarity(matrix[0], matrix[1])[0][0])


def _factor(name, fraction, points, detail):
    return {"name": name, "score": round(max(0, min(fraction, 1)) * points, 1), "max": points, "detail": detail}


def score_resume(text, parsed, job_title, description, required_skills, keywords):
    have = set(parsed.get("skills", []))
    matched = [s for s in required_skills if s in have]
    missing = [s for s in required_skills if s not in have]
    stems = {_stem(w) for w in _words(text)}
    matched_kw = [k for k in keywords if _stem(k) in stems]
    missing_kw = [k for k in keywords if _stem(k) not in stems]

    skill_fraction = len(matched) / len(required_skills) if required_skills else 0
    keyword_fraction = len(matched_kw) / len(keywords) if keywords else skill_fraction
    if not required_skills:
        skill_fraction = keyword_fraction

    similarity = _similarity(text, f"{job_title}\n{description}")

    asked = [int(n) for n in re.findall(r"(\d+)\+?\s*(?:-\s*\d+\s*)?years?", description.lower()) if int(n) <= 20]
    years = parsed.get("experience_years", 0)
    if asked and min(asked) > 0:
        experience = years / min(asked)
        experience_detail = f"Job asks for {min(asked)}+ years; resume shows about {years:g}."
    else:
        experience = 0.6 * bool(parsed.get("experience")) + 0.4 * bool(parsed.get("projects"))
        experience_detail = "No minimum years asked; based on experience and project sections."

    checks = {
        "email": bool(parsed.get("email")), "phone": bool(parsed.get("phone")),
        "summary": bool(parsed.get("summary")), "skills": "skills" in parsed.get("sections_found", []),
        "education": bool(parsed.get("education")),
        "experience or projects": bool(parsed.get("experience") or parsed.get("projects")),
    }
    absent = [name for name, ok in checks.items() if not ok]

    breakdown = [
        _factor("Skill match", skill_fraction, 50,
                f"{len(matched)} of {len(required_skills)} required skills found." if required_skills
                else "No listed skills recognised in the job, so keywords were used."),
        _factor("Keyword coverage", keyword_fraction, 20, f"{len(matched_kw)} of {len(keywords)} job keywords found."),
        _factor("Text similarity", similarity / 0.35, 10, f"TF-IDF cosine similarity {similarity:.2f}."),
        _factor("Experience", experience, 10, experience_detail),
        _factor("Resume structure", sum(checks.values()) / len(checks), 10,
                "All key parts present." if not absent else "Missing: " + ", ".join(absent) + "."),
    ]
    return {
        "ats_score": int(sum(f["score"] for f in breakdown) + 0.5),
        "matching_skills": matched, "missing_skills": missing,
        "matched_keywords": matched_kw, "missing_keywords": missing_kw,
        "breakdown": breakdown,
    }
