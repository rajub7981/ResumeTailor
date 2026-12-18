import os
import re

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.db.models import Avg, Max
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from . import ai, exports
from .matching import analyze_job, score_resume
from .models import AIRecommendation, JobDescription, Resume, ResumeAnalysis, User
from .parsing import ResumeError, extract_text, parse_resume

PROFILE_FIELDS = ["full_name", "phone", "location", "headline", "linkedin", "target_role"]
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


class LoginThrottle(AnonRateThrottle):
    scope = "login"


def error(message, status=400):
    return Response({"error": message}, status=status)


def field(request, name, limit=200):
    value = request.data.get(name, "") if hasattr(request.data, "get") else ""
    return str(value or "").strip()[:limit]


def as_id(value):
    text = str(value)
    return int(text) if text.isdigit() else 0


# ---------- serialisers ----------

def user_data(user):
    return {"id": user.id, "username": user.username, "email": user.email,
            "date_joined": user.date_joined, **{f: getattr(user, f) for f in PROFILE_FIELDS}}


def resume_data(resume, full=False):
    data = {"id": resume.id, "file_name": resume.file_name, "file_size": resume.file_size,
            "uploaded_at": resume.uploaded_at, "skills": resume.parsed.get("skills", [])}
    if full:
        data |= {"parsed": resume.parsed, "extracted_text": resume.extracted_text}
    return data


def job_data(job):
    latest = job.analyses.first()
    return {"id": job.id, "job_title": job.job_title, "company": job.company, "description": job.description,
            "required_skills": job.required_skills, "keywords": job.keywords, "status": job.status,
            "created_at": job.created_at,
            "latest_analysis": latest and {"id": latest.id, "ats_score": latest.ats_score}}


def analysis_data(a, full=False):
    data = {"id": a.id, "ats_score": a.ats_score, "created_at": a.created_at,
            "job_id": a.job_id, "job_title": a.job.job_title, "company": a.job.company,
            "resume_id": a.resume_id, "file_name": a.resume.file_name,
            "matched_count": len(a.matching_skills), "missing_count": len(a.missing_skills),
            "has_tailored": bool(a.tailored)}
    if full:
        data |= {k: getattr(a, k) for k in ["matching_skills", "missing_skills", "matched_keywords",
                                            "missing_keywords", "breakdown", "tailored"]}
        data["recommendations"] = [{"id": r.id, "section": r.section, "suggestion": r.suggestion,
                                    "source": r.source} for r in a.recommendations.all()]
        data["parsed"] = a.resume.parsed
        data["extracted_text"] = a.resume.extracted_text
    return data


def own_analysis(request, pk):
    return get_object_or_404(ResumeAnalysis.objects.select_related("job", "resume"),
                             pk=pk, resume__user=request.user)


def download(content, name, content_type):
    response = HttpResponse(content, content_type=content_type)
    safe = re.sub(r"[^A-Za-z0-9._ -]", "", name) or "download"
    response["Content-Disposition"] = f'attachment; filename="{safe}"'
    return response


# ---------- authentication ----------

@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    username = field(request, "username", 30)
    email = field(request, "email", 254).lower()
    password = str(request.data.get("password", ""))
    if not re.fullmatch(r"[A-Za-z0-9_.]{3,30}", username):
        return error("Username needs 3-30 letters, numbers, dots or underscores.")
    try:
        validate_email(email)
        validate_password(password, User(username=username, email=email))
    except ValidationError as exc:
        return error(" ".join(exc.messages))
    if User.objects.filter(username__iexact=username).exists():
        return error("That username is taken.")
    if User.objects.filter(email__iexact=email).exists():
        return error("An account with this email already exists.")
    try:
        user = User.objects.create_user(username=username, email=email, password=password,
                                        full_name=field(request, "full_name", 120))
    except IntegrityError:
        return error("That username or email is taken.")
    return Response({"token": Token.objects.create(user=user).key, "user": user_data(user)}, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def login(request):
    identifier = field(request, "identifier", 254)
    if "@" in identifier:
        match = User.objects.filter(email__iexact=identifier).first()
        identifier = match.username if match else identifier
    user = authenticate(username=identifier, password=str(request.data.get("password", "")))
    if not user:
        return error("Wrong username, email or password.", 401)
    user.last_login = timezone.now()
    user.save(update_fields=["last_login"])
    return Response({"token": Token.objects.get_or_create(user=user)[0].key, "user": user_data(user)})


@api_view(["POST"])
def logout(request):
    Token.objects.filter(user=request.user).delete()
    return Response(status=204)


@api_view(["GET", "PUT"])
def profile(request):
    user = request.user
    if request.method == "PUT":
        for name in PROFILE_FIELDS:
            if name in request.data:
                setattr(user, name, field(request, name, User._meta.get_field(name).max_length))
        if "email" in request.data:
            email = field(request, "email", 254).lower()
            try:
                validate_email(email)
            except ValidationError:
                return error("Enter a valid email address.")
            if User.objects.filter(email__iexact=email).exclude(pk=user.pk).exists():
                return error("Another account uses this email.")
            user.email = email
        user.save()
    return Response(user_data(user))


@api_view(["POST"])
def change_password(request):
    if not request.user.check_password(str(request.data.get("current_password", ""))):
        return error("Current password is wrong.")
    new = str(request.data.get("new_password", ""))
    try:
        validate_password(new, request.user)
    except ValidationError as exc:
        return error(" ".join(exc.messages))
    request.user.set_password(new)
    request.user.save()
    Token.objects.filter(user=request.user).delete()
    return Response({"token": Token.objects.create(user=request.user).key})


# ---------- dashboard ----------

@api_view(["GET"])
def dashboard(request):
    analyses = ResumeAnalysis.objects.filter(resume__user=request.user).select_related("job", "resume")
    jobs = request.user.jobs.all()
    stats = analyses.aggregate(average=Avg("ats_score"), best=Max("ats_score"))
    missing = {}
    for skills in analyses.values_list("missing_skills", flat=True):
        for skill in skills:
            missing[skill] = missing.get(skill, 0) + 1
    return Response({
        "applications": jobs.count(),
        "applied": jobs.exclude(status="Saved").count(),
        "resumes": request.user.resumes.count(),
        "analyses": analyses.count(),
        "average_score": round(stats["average"]) if stats["average"] is not None else None,
        "best_score": stats["best"],
        "by_status": {s: jobs.filter(status=s).count() for s in JobDescription.STATUSES},
        "recent": [analysis_data(a) for a in analyses[:5]],
        "trend": [{"label": a.job.job_title, "score": a.ats_score} for a in reversed(analyses[:8])],
        "top_missing": sorted(missing.items(), key=lambda kv: (-kv[1], kv[0]))[:6],
    })


# ---------- resumes ----------

@api_view(["GET", "POST"])
def resumes(request):
    if request.method == "GET":
        return Response([resume_data(r) for r in request.user.resumes.all()])
    upload = request.FILES.get("file")
    if not upload:
        return error("Choose a PDF or DOCX file.")
    name = os.path.basename(upload.name)[-200:]
    extension = os.path.splitext(name)[1].lower()
    if extension not in (".pdf", ".docx"):
        return error("Only PDF and DOCX files are supported.")
    if upload.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        return error(f"The file is larger than {settings.MAX_UPLOAD_MB} MB.")
    data = upload.read()
    try:
        text = extract_text(data, extension)
    except ResumeError as exc:
        return error(str(exc))
    resume = Resume(user=request.user, file_name=name, file_size=len(data), extracted_text=text,
                    parsed=parse_resume(text))
    resume.file.save(f"{request.user.id}_{os.urandom(8).hex()}{extension}", ContentFile(data), save=False)
    resume.save()
    return Response(resume_data(resume, full=True), status=201)


@api_view(["GET", "DELETE"])
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if request.method == "DELETE":
        resume.file.delete(save=False)
        resume.delete()
        return Response(status=204)
    return Response(resume_data(resume, full=True))


@api_view(["GET"])
def resume_download(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if not resume.file or not resume.file.storage.exists(resume.file.name):
        return error("The stored file is missing.", 404)
    return FileResponse(resume.file.open("rb"), as_attachment=True, filename=resume.file_name)


# ---------- job descriptions ----------

@api_view(["GET", "POST"])
def jobs(request):
    if request.method == "GET":
        return Response([job_data(j) for j in request.user.jobs.all()])
    title = field(request, "job_title", 160)
    description = field(request, "description", 15000)
    if not title:
        return error("Enter the job title.")
    if len(description.split()) < 15:
        return error("Paste the full job description (at least 15 words).")
    skills, keywords = analyze_job(title, description)
    job = JobDescription.objects.create(user=request.user, job_title=title, company=field(request, "company", 160),
                                        description=description, required_skills=skills, keywords=keywords)
    return Response(job_data(job), status=201)


@api_view(["PATCH", "DELETE"])
def job_detail(request, pk):
    job = get_object_or_404(JobDescription, pk=pk, user=request.user)
    if request.method == "DELETE":
        job.delete()
        return Response(status=204)
    status = field(request, "status", 20)
    if status not in JobDescription.STATUSES:
        return error("Unknown status.")
    job.status = status
    job.save(update_fields=["status"])
    return Response(job_data(job))


# ---------- analysis ----------

@api_view(["GET", "POST"])
def analyses(request):
    if request.method == "GET":
        rows = ResumeAnalysis.objects.filter(resume__user=request.user).select_related("job", "resume")
        return Response([analysis_data(a) for a in rows])
    resume = get_object_or_404(Resume, pk=as_id(request.data.get("resume_id")), user=request.user)
    job = get_object_or_404(JobDescription, pk=as_id(request.data.get("job_id")), user=request.user)
    result = score_resume(resume.extracted_text, resume.parsed, job.job_title, job.description,
                          job.required_skills, job.keywords)
    analysis = ResumeAnalysis.objects.create(resume=resume, job=job, **result)
    return Response(analysis_data(analysis, full=True), status=201)


@api_view(["GET", "DELETE"])
def analysis_detail(request, pk):
    analysis = own_analysis(request, pk)
    if request.method == "DELETE":
        analysis.delete()
        return Response(status=204)
    return Response(analysis_data(analysis, full=True))


@api_view(["POST"])
def suggestions(request, pk):
    analysis = own_analysis(request, pk)
    items, source, note = ai.suggest(analysis)
    with transaction.atomic():
        analysis.recommendations.all().delete()
        AIRecommendation.objects.bulk_create(
            [AIRecommendation(analysis=analysis, source=source, **item) for item in items])
    return Response({**analysis_data(analysis, full=True), "note": note})


@api_view(["POST", "PUT"])
def tailored(request, pk):
    analysis = own_analysis(request, pk)
    if request.method == "POST":
        analysis.tailored = ai.tailor(analysis)
    else:
        if not analysis.tailored:
            return error("Create the tailored resume first.")
        edited = dict(analysis.tailored)
        if "summary" in request.data:
            edited["summary"] = field(request, "summary", 3000)
        for key in ["skills", "experience", "projects", "education", "certifications"]:
            value = request.data.get(key)
            if isinstance(value, list):
                edited[key] = [str(x).strip()[:600] for x in value if str(x).strip()][:60]
        analysis.tailored = edited
    analysis.save(update_fields=["tailored"])
    return Response(analysis_data(analysis, full=True))


@api_view(["GET"])
def export_resume(request, pk, kind):
    analysis = own_analysis(request, pk)
    if not analysis.tailored:
        return error("Create the tailored resume first.")
    stem = f"Tailored resume {analysis.job.job_title}"
    if kind == "docx":
        return download(exports.resume_docx(analysis.tailored), stem + ".docx", DOCX_TYPE)
    if kind == "pdf":
        return download(exports.resume_pdf(analysis.tailored), stem + ".pdf", "application/pdf")
    return error("Choose pdf or docx.", 404)


@api_view(["GET"])
def export_report(request, pk):
    analysis = own_analysis(request, pk)
    content = exports.report_pdf(analysis, list(analysis.recommendations.all()))
    return download(content, f"ATS report {analysis.job.job_title}.pdf", "application/pdf")


@api_view(["GET"])
def ai_status(request):
    return Response({"gemini": bool(settings.GEMINI_API_KEY), "model": settings.GEMINI_MODEL})
