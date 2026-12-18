"""Walks through the running app in a browser and saves the report screenshots (Figures 6.1 - 6.11).

Start the backend and frontend first, then:
    pip install playwright reportlab
    playwright install chromium
    python scripts/take_screenshots.py
It creates a new demo account each run, filled with made-up sample data."""
import secrets
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5173"
USER = f"priya_{secrets.token_hex(2)}"
PASSWORD = f"Demo!{secrets.token_urlsafe(9)}"

JOBS = [
    ("Data Analyst", "Sample Insights", "Applied",
     "Analyse business data using SQL, Python, Excel and Power BI. Prepare dashboards and reports, apply statistics "
     "and explain findings to stakeholders. Pandas and Tableau are useful."),
    ("Frontend Developer", "Sample Studio", "Interview",
     "Create responsive interfaces using React, JavaScript, TypeScript, HTML and CSS. Work with REST APIs, Git and "
     "Figma designs. Care about accessibility and performance of web pages."),
    ("Python Full Stack Developer", "Sample Technologies", "Saved",
     "We are looking for a developer to design REST APIs with Python and Django and build React interfaces. "
     "Required: MySQL, Git, JavaScript, Docker and AWS. You will write unit tests, review code and deploy "
     "services with CI/CD pipelines. Good communication and problem solving."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 574}, device_scale_factor=2,
                                accept_downloads=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(f"{m.text} @ {page.url}"))
        page.on("dialog", lambda d: d.accept())

        def shot(name):
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            page.evaluate("window.scrollTo(0, 0)")
            time.sleep(0.3)
            page.screenshot(path=str(OUT / f"{name}.png"))
            wide = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            tall = page.evaluate("document.documentElement.scrollHeight")
            print(f"{name}: height {tall}{'  HORIZONTAL OVERFLOW' if wide else ''}")

        def go(path):
            page.goto(BASE + path)
            page.wait_for_load_state("networkidle")

        def button(name):
            page.get_by_role("button", name=name, exact=True).click()
            page.wait_for_load_state("networkidle")
            time.sleep(0.4)

        def save(name):
            with page.expect_download() as info:
                page.get_by_role("button", name=name, exact=True).first.click()
            path = Path(info.value.path())
            print(f"  downloaded {info.value.suggested_filename} ({path.stat().st_size} bytes)")

        go("/")
        shot("6.1_home")

        go("/register")
        for label, value in [("Full name", "Priya Sharma"), ("Username", USER),
                             ("Email", f"{USER}@example.com"), ("Password", PASSWORD),
                             ("Confirm password", PASSWORD)]:
            page.get_by_label(label, exact=True).fill(value)
        shot("6.2_register")
        button("Create account")
        page.wait_for_url("**/app")

        page.get_by_role("button", name="Log out").click()
        page.wait_for_url("**/login")
        page.get_by_label("Username or email").fill(USER)
        page.get_by_label("Password").fill("wrong-password")
        button("Log in")
        assert page.get_by_role("alert").inner_text().startswith("Wrong")
        errors.clear()  # the 401 above is expected
        page.get_by_label("Password").fill(PASSWORD)
        page.get_by_role("alert").wait_for(state="visible")
        go("/login")
        page.get_by_label("Username or email").fill(USER)
        page.get_by_label("Password").fill(PASSWORD)
        shot("6.3_login")
        button("Log in")
        page.wait_for_url("**/app")

        go("/app/upload")
        page.locator("input[type=file]").set_input_files(str(ROOT / "samples" / "sample_resume.pdf"))
        page.get_by_text("uploaded and read").wait_for()
        shot("6.5_upload")

        for index, (title, company, status, text) in enumerate(JOBS):
            go("/app/job")
            page.get_by_label("Job title").fill(title)
            page.get_by_label("Company").fill(company)
            page.get_by_label("Job description").fill(text)
            if index == len(JOBS) - 1:
                shot("6.6_job_description")
            button("Analyse resume")
            page.wait_for_url("**/app/analysis/*")

        go("/app/history")
        for title, _, status, _ in JOBS:
            page.get_by_label(f"Status for {title}").select_option(status)
            page.wait_for_load_state("networkidle")
        shot("extra_history")

        go("/app")
        shot("6.4_dashboard")
        go("/app/analysis")
        page.get_by_text("Extracted information").wait_for()
        shot("6.7_analysis")
        go("/app/score")
        page.get_by_text("How the score is made up").wait_for()
        shot("6.8_ats_score")
        save("Download report")
        go("/app/skills")
        page.get_by_text("Matched keywords").wait_for()
        shot("6.9_missing_skills")
        go("/app/suggestions")
        button("Generate suggestions")
        page.locator(".suggestions li").first.wait_for()
        shot("6.10_suggestions")
        go("/app/tailored")
        button("Create tailored resume")
        page.locator("article.resume").wait_for()
        shot("6.11_tailored")
        save("Download PDF")
        save("Download Word")
        button("Edit")
        page.get_by_label("Summary").fill("Edited summary for testing.")
        button("Save changes")
        assert "Edited summary for testing." in page.locator("article.resume").inner_text()

        go("/app/downloads")
        shot("extra_downloads")
        save("Download")

        go("/app/profile")
        page.get_by_label("Location").fill("Hyderabad")
        page.get_by_label("Headline").fill("Computer science student")
        button("Save profile")
        page.get_by_text("Profile saved.").wait_for()
        go("/app/profile")
        assert page.get_by_label("Location").input_value() == "Hyderabad"
        shot("extra_profile")

        page.set_viewport_size({"width": 390, "height": 800})
        for path in ["/", "/app", "/app/history", "/app/job", "/app/score"]:
            go(path)
            shot("mobile" + (path.replace("/", "_") or "_home"))
        browser.close()
    print("Browser errors:", errors or "none")


if __name__ == "__main__":
    main()
