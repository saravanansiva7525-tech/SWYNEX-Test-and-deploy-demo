# Test and Deploy Demo: Recruiter Dashboard

Swynex Full Stack Internship, Task 4. Simulated recruitment portal; all data is synthetic.
Continues from [Task 3](https://github.com/saravanansiva7525-tech/recruiter-dashboard-task3).

**Live demo:** https://saravanansiva7525-tech.github.io/SWYNEX-Test-and-deploy-demo/

## Run locally (Python 3.10+)
    python app.py              # http://127.0.0.1:8000
    python tests/test_api.py   # 12 API tests, no packages needed
    python scripts/build_demo.py   # rebuilds docs/index.html

Browser tests need Playwright:

    pip install playwright
    playwright install chromium
    python tests/e2e.py                 # local server and static demo
    python tests/e2e.py <live demo URL> # after deployment

## Deploy
GitHub repository > Settings > Pages > Deploy from a branch > `main`, folder `/docs` > Save.

## Workflow
`data/practice-data.csv` (original, unchanged) -> `app.py` (validate, API) -> dashboard ->
`output/` (working copy, audit log). `scripts/build_demo.py` turns the same data and page into `docs/index.html`.

## Validation
`evidence/validation-results.csv`, test logs and screenshots. See `DECISIONS.md` for decisions and limitations.

Built with AI assistance (Claude).
