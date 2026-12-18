"""Measures the values for Tables 6.1 and 6.2 of the report against the running backend."""
import json, statistics, time, urllib.request, urllib.error, uuid, io

BASE = "http://127.0.0.1:8000/api/"
tok = None

def call(path, method="GET", body=None, raw=None, ctype=None):
    h = {"Authorization": f"Token {tok}"} if tok else {}
    data = raw
    if body is not None:
        data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    if ctype: h["Content-Type"] = ctype
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(r) as resp:
            out = resp.read(); code = resp.status
    except urllib.error.HTTPError as e:
        out = e.read(); code = e.code
    ms = (time.perf_counter() - t) * 1000
    try: out = json.loads(out)
    except Exception: pass
    return code, out, ms

def multipart(name, content):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n').encode() + content + f"\r\n--{b}--\r\n".encode()
    return body, f"multipart/form-data; boundary={b}"

u = "m" + uuid.uuid4().hex[:6]; pw = "Meas!" + uuid.uuid4().hex[:8]
res = {}
res["register"] = call("auth/register/", "POST", {"username": u, "email": f"{u}@example.com", "password": pw})[0]
code, out, _ = call("auth/login/", "POST", {"identifier": u, "password": "wrong-pass-1"}); res["wrong_pw"] = code
code, out, _ = call("auth/login/", "POST", {"identifier": u, "password": pw}); tok = out["token"]; res["login"] = code

pdf = open("samples/sample_resume.pdf", "rb").read()
from docx import Document
d = Document(); [d.add_paragraph(l) for l in open("scripts/make_sample_resume.py").read().split('"""')[2].split("\n")[:0]]
valid = []
for name, data in [("a.pdf", pdf), ("b.pdf", pdf)]:
    b, c = multipart(name, data); valid.append(call("resumes/", "POST", raw=b, ctype=c))
res["valid_uploads"] = [v[0] for v in valid]
parsed = valid[0][1]["parsed"]
expected = {"name": "Priya Sharma", "email": "priya.sharma@example.com"}
fields = [parsed["name"] == expected["name"], parsed["email"] == expected["email"], bool(parsed["phone"]),
          len(parsed["education"]) == 1, len(parsed["experience"]) == 4, len(parsed["projects"]) == 2,
          len(parsed["certifications"]) == 1]
res["extraction_fields_ok"] = f"{sum(fields)}/{len(fields)}"
truth = {"Python","Django","React","JavaScript","HTML","CSS","MySQL","Git","Data Structures","Teamwork","REST API","Unit testing"}
got = set(parsed["skills"]); res["skills_found"] = sorted(got)
res["skill_precision"] = len(got & truth) / len(got); res["skill_recall"] = len(got & truth) / len(truth)
res["bad_type"] = call("resumes/", "POST", raw=multipart("x.txt", b"hello world")[0], ctype=multipart("x.txt", b"")[1])[0]
b, c = multipart("big.pdf", b"%PDF" + b"0" * (5 * 1024 * 1024 + 10)); res["oversize"] = call("resumes/", "POST", raw=b, ctype=c)[0]
b, c = multipart("fake.pdf", b"not really a pdf at all"); res["fake_pdf"] = call("resumes/", "POST", raw=b, ctype=c)[0]

JOB = ("We are looking for a developer to design REST APIs with Python and Django and build React interfaces. "
       "Required: MySQL, Git, JavaScript, Docker and AWS. You will write unit tests, review code and deploy services with CI/CD pipelines.")
code, job, _ = call("jobs/", "POST", {"job_title": "Python Full Stack Developer", "description": JOB})
res["job"] = code; res["job_skills"] = job["required_skills"]
rid = valid[0][1]["id"]; scores, times = [], []
for _ in range(10):
    code, a, ms = call("analyses/", "POST", {"resume_id": rid, "job_id": job["id"]}); scores.append(a["ats_score"]); times.append(ms)
res["scores"] = sorted(set(scores)); res["analysis_ms_median"] = statistics.median(times); res["analysis_ms_max"] = max(times)
aid = a["id"]
code, s, ms = call(f"analyses/{aid}/suggestions/", "POST"); res["suggest"] = (code, len(s["recommendations"]), s["recommendations"][0]["source"], ms)
code, t, ms = call(f"analyses/{aid}/tailored/", "POST"); res["tailor"] = (code, ms)
res["login_ms"] = call("auth/login/", "POST", {"identifier": u, "password": pw})[2]
res["dashboard_ms"] = statistics.median(call("dashboard/")[2] for _ in range(10))
print(json.dumps(res, indent=1, default=str))
