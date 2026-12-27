"""Same browser checks against the Python app and the static demo. Usage: python tests/e2e.py [URL]
Needs Playwright (pip install playwright; playwright install chromium)."""
import sys, tempfile, threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from app import Store, make_handler

def check(browser, url, name):
    page = browser.new_page(viewport={"width": 1200, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url)
    rows = page.locator("#rows tr")
    def shot(label):
        page.screenshot(path=str(ROOT / f"evidence/{name}-{label}.png"))
    def ok(label):
        print(f"PASS [{name}] {label}")
    expect(rows).to_have_count(24); ok("T01 loads 24 rows")
    page.locator(".card", has_text="Pending").click()
    expect(rows).to_have_count(10); shot("T01-pending"); ok("T01 pending filter shows 10")
    page.locator("#q").fill("zzz")
    expect(page.locator("#count")).to_have_text("No applications match these filters."); shot("T02-empty"); ok("T02 empty result message")
    page.locator("#reset").click(); expect(rows).to_have_count(24)
    page.locator("#actor").select_option("viewer"); rows.first.click()
    expect(page.get_by_role("button", name="Mark open")).to_be_disabled(); shot("T03-viewer"); ok("T03 viewer buttons disabled")
    code = page.evaluate("""async()=>(await fetch('/api/applications/APPLICATION-0001/status',{method:'PATCH',
        headers:{'X-Reviewer-Role':'viewer'},body:'{"status":"open"}'})).status""")
    assert code == 403, code; ok("T03 viewer PATCH returns 403")
    page.locator("#actor").select_option("recruiter")
    page.get_by_role("button", name="Mark open").click()
    expect(page.locator("#rows tr").first).to_contain_text("open"); shot("T04-update"); ok("T04 recruiter moves pending to open")
    code = page.evaluate("""async()=>(await fetch('/api/applications/APPLICATION-0004/status',{method:'PATCH',
        headers:{'X-Reviewer-Role':'recruiter'},body:'{"status":"open"}'})).status""")
    assert code == 409, code; ok("T05 closed cannot reopen (409)")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390; shot("T06-mobile"); ok("T06 no sideways scroll at 390px")
    assert not errors, errors; ok("no JavaScript errors")
    page.close()

with sync_playwright() as p:
    browser = p.chromium.launch()
    if len(sys.argv) > 1:
        check(browser, sys.argv[1], "live")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Store(out=tmp)))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            check(browser, f"http://127.0.0.1:{server.server_port}/", "server")
            server.shutdown()
        check(browser, (ROOT / "docs/index.html").as_uri(), "demo")
    browser.close()
