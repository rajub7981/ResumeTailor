"""Run with:  python manage.py test core   (uses a temporary MySQL test database)."""
import io
import json
import tempfile
from unittest import mock

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import override_settings
from docx import Document
from rest_framework.test import APITestCase

from .models import User

RESUME = ["Asha Verma", "asha.verma@example.com | +91 98765 43210", "Summary",
          "Computer science graduate who builds web applications with Python and React.", "Skills",
          "Python, Django, React, MySQL, Git, HTML, CSS", "Experience",
          "Web Development Intern, Example Labs, 6 months",
          "Built REST APIs in Django used by 120 students", "Projects",
          "Library manager using Django and MySQL", "Education", "B.Tech CSE, 2026"]
JOB = ("We need a Python developer with Django, React, MySQL, Docker and AWS experience to build "
       "REST APIs, review code and deploy services for our education platform.")
PASSWORD = "Str0ng!Pass#26"


def docx_bytes(lines=RESUME):
    document = Document()
    for line in lines:
        document.add_paragraph(line)
    stream = io.BytesIO()
    document.save(stream)
    return stream.getvalue()


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(), GEMINI_API_KEY="")
class ResumeAITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.token = self.register("asha")
        self.auth(self.token)

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")

    def register(self, name):
        self.client.credentials()
        response = self.client.post("/api/auth/register/", {
            "username": name, "email": f"{name}@example.com", "password": PASSWORD}, format="json")
        self.assertEqual(response.status_code, 201, response.content)
        return response.data["token"]

    def upload(self, name="asha.docx", data=None):
        file = SimpleUploadedFile(name, data if data is not None else docx_bytes())
        return self.client.post("/api/resumes/", {"file": file}, format="multipart")

    def analyse(self):
        resume = self.upload().data
        job = self.client.post("/api/jobs/", {"job_title": "Python Developer", "description": JOB},
                               format="json").data
        response = self.client.post("/api/analyses/", {"resume_id": resume["id"], "job_id": job["id"]},
                                    format="json")
        self.assertEqual(response.status_code, 201, response.content)
        return response.data

    def test_database_is_mysql_and_password_is_hashed(self):
        self.assertEqual(connection.vendor, "mysql")
        with connection.cursor() as cursor:
            cursor.execute("SELECT password FROM `USER` WHERE username='asha'")
            stored = cursor.fetchone()[0]
        self.assertTrue(stored.startswith("pbkdf2_sha256$"))
        self.assertNotIn(PASSWORD, stored)

    def test_login(self):
        self.client.credentials()
        for identifier in ("asha", "asha@example.com"):
            good = self.client.post("/api/auth/login/", {"identifier": identifier, "password": PASSWORD}, format="json")
            self.assertEqual(good.status_code, 200)
        bad = self.client.post("/api/auth/login/", {"identifier": "asha", "password": "nope"}, format="json")
        self.assertEqual(bad.status_code, 401)
        self.assertEqual(self.client.get("/api/dashboard/").status_code, 401)

    def test_weak_password_and_duplicate_rejected(self):
        self.client.credentials()
        weak = self.client.post("/api/auth/register/", {"username": "ravi", "email": "r@example.com",
                                                        "password": "12345678"}, format="json")
        self.assertEqual(weak.status_code, 400)
        again = self.client.post("/api/auth/register/", {"username": "asha", "email": "x@example.com",
                                                         "password": PASSWORD}, format="json")
        self.assertEqual(again.status_code, 400)

    def test_upload_extracts_information(self):
        response = self.upload()
        self.assertEqual(response.status_code, 201)
        parsed = response.data["parsed"]
        self.assertEqual(parsed["name"], "Asha Verma")
        self.assertEqual(parsed["email"], "asha.verma@example.com")
        self.assertLessEqual({"Python", "Django", "React", "MySQL", "Git"}, set(parsed["skills"]))
        self.assertTrue(parsed["education"] and parsed["experience"] and parsed["projects"])

    def test_bad_uploads_rejected(self):
        self.assertEqual(self.upload("a.txt", b"hello").status_code, 400)
        self.assertEqual(self.upload("a.pdf", b"not a pdf").status_code, 400)
        self.assertEqual(self.upload("big.pdf", b"%PDF" + b"0" * (5 * 1024 * 1024 + 1)).status_code, 400)

    def test_analysis_score_and_skills(self):
        result = self.analyse()
        self.assertIn("Django", result["matching_skills"])
        self.assertLessEqual({"Docker", "AWS"}, set(result["missing_skills"]))
        self.assertTrue(0 < result["ats_score"] < 100)
        self.assertAlmostEqual(sum(f["score"] for f in result["breakdown"]), result["ats_score"], delta=0.51)

    def test_suggestions_tailoring_and_downloads(self):
        pk = self.analyse()["id"]
        suggested = self.client.post(f"/api/analyses/{pk}/suggestions/").data
        self.assertTrue(suggested["recommendations"])
        self.assertEqual(suggested["recommendations"][0]["source"], "Built-in rules")
        made = self.client.post(f"/api/analyses/{pk}/tailored/").data["tailored"]
        self.assertNotIn("Docker", made["skills"])  # never claim a skill the resume lacks
        edited = self.client.put(f"/api/analyses/{pk}/tailored/", {"summary": "My own summary"}, format="json")
        self.assertEqual(edited.data["tailored"]["summary"], "My own summary")
        for path, magic in [("export/pdf", b"%PDF"), ("export/docx", b"PK"), ("report", b"%PDF")]:
            response = self.client.get(f"/api/analyses/{pk}/{path}/")
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.content.startswith(magic))

    @override_settings(GEMINI_API_KEY="test-key")
    def test_gemini_reply_is_used_and_invented_skills_are_dropped(self):
        pk = self.analyse()["id"]

        def reply(payload):
            body = {"candidates": [{"content": {"parts": [{"text": json.dumps(payload)}]}}]}
            return io.BytesIO(json.dumps(body).encode())

        with mock.patch("urllib.request.urlopen", return_value=reply(
                {"suggestions": [{"section": "Summary", "suggestion": "Mention Django."}]})):
            data = self.client.post(f"/api/analyses/{pk}/suggestions/").data
        self.assertEqual(data["recommendations"][0]["source"], "Gemini")
        with mock.patch("urllib.request.urlopen", return_value=reply(
                {"summary": "S", "skills": ["Django", "Kubernetes"], "experience": [], "projects": []})):
            made = self.client.post(f"/api/analyses/{pk}/tailored/").data["tailored"]
        self.assertEqual(made["skills"], ["Django"])
        with mock.patch("urllib.request.urlopen", side_effect=OSError("offline")):
            data = self.client.post(f"/api/analyses/{pk}/suggestions/").data
        self.assertIn("could not be reached", data["note"])

    def test_users_cannot_see_each_others_data(self):
        result = self.analyse()
        self.auth(self.register("meera"))
        for url in [f"/api/analyses/{result['id']}/", f"/api/resumes/{result['resume_id']}/",
                    f"/api/resumes/{result['resume_id']}/download/", f"/api/analyses/{result['id']}/report/"]:
            self.assertEqual(self.client.get(url).status_code, 404, url)
        self.assertEqual(self.client.delete(f"/api/jobs/{result['job_id']}/").status_code, 404)

    def test_profile_status_dashboard_and_password(self):
        result = self.analyse()
        self.client.put("/api/profile/", {"full_name": "Asha V", "location": "Hyderabad"}, format="json")
        self.assertEqual(User.objects.get(username="asha").location, "Hyderabad")
        self.client.patch(f"/api/jobs/{result['job_id']}/", {"status": "Applied"}, format="json")
        dashboard = self.client.get("/api/dashboard/").data
        self.assertEqual((dashboard["applications"], dashboard["applied"], dashboard["analyses"]), (1, 1, 1))
        changed = self.client.post("/api/profile/password/", {"current_password": PASSWORD,
                                                             "new_password": "An0ther!Pass#27"}, format="json")
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(self.client.get("/api/dashboard/").status_code, 401)  # old token revoked
