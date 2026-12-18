"""Tables follow the E-R diagram of the project report (Figure 4.7 / Table 4.1)."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.BigAutoField(primary_key=True, db_column="user_id")
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=120, blank=True)
    headline = models.CharField(max_length=160, blank=True)
    linkedin = models.CharField(max_length=200, blank=True)
    target_role = models.CharField(max_length=120, blank=True)

    class Meta:
        db_table = "USER"


class Resume(models.Model):
    id = models.BigAutoField(primary_key=True, db_column="resume_id")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="resumes")
    file_name = models.CharField(max_length=255)
    file = models.FileField(upload_to="resumes/", db_column="file_path", max_length=300)
    file_size = models.PositiveIntegerField(default=0)
    extracted_text = models.TextField()
    parsed = models.JSONField(default=dict)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "RESUME"
        ordering = ["-uploaded_at", "-id"]


class JobDescription(models.Model):
    STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]

    id = models.BigAutoField(primary_key=True, db_column="job_id")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="jobs")
    job_title = models.CharField(max_length=160)
    company = models.CharField(max_length=160, blank=True)
    description = models.TextField()
    required_skills = models.JSONField(default=list)
    keywords = models.JSONField(default=list)
    status = models.CharField(max_length=20, default="Saved", choices=[(s, s) for s in STATUSES])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "JOB_DESCRIPTION"
        ordering = ["-created_at", "-id"]


class ResumeAnalysis(models.Model):
    id = models.BigAutoField(primary_key=True, db_column="analysis_id")
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="analyses")
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name="analyses")
    ats_score = models.PositiveSmallIntegerField()
    matching_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    matched_keywords = models.JSONField(default=list)
    missing_keywords = models.JSONField(default=list)
    breakdown = models.JSONField(default=list)
    tailored = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "RESUME_ANALYSIS"
        ordering = ["-created_at", "-id"]


class AIRecommendation(models.Model):
    id = models.BigAutoField(primary_key=True, db_column="recommendation_id")
    analysis = models.ForeignKey(ResumeAnalysis, on_delete=models.CASCADE, related_name="recommendations")
    section = models.CharField(max_length=60)
    suggestion = models.TextField()
    source = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "AI_RECOMMENDATION"
        ordering = ["id"]
