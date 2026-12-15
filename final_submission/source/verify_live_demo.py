"""Smoke-test the static mirror in a fresh Chromium context."""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PORT = 8511
URL = f"http://127.0.0.1:{PORT}/"
proc = subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--directory",str(ROOT/"docs")],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(30):
        try:urllib.request.urlopen(URL,timeout=1);break
        except Exception:time.sleep(.3)
    else:raise RuntimeError("Static server did not start")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        page=browser.new_page(viewport={"width":1500,"height":1100})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(URL,wait_until="networkidle",timeout=30000)
        page.get_by_text("759",exact=True).first.wait_for()
        page.get_by_text("12",exact=True).first.wait_for()
        page.get_by_role("button",name="Reconciliation workbench").click()
        page.locator("#workbench-search").fill("RF-1098")
        assert "1 of 759" in page.locator("#workbench-count").inner_text()
        page.get_by_role("button",name="Case investigation").click()
        assert "nomad travel / BLR-MAA" in page.locator("#case-body").inner_text()
        page.get_by_role("button",name="Omnichannel intake").click()
        page.locator("#example").select_option("nomad")
        page.locator("#parse").click()
        assert "No payout date is confirmed" in page.locator("#intake-output").inner_text()
        page.get_by_role("button",name="Operations copilot").click()
        page.locator("#question").fill("Why is RF-1098 at risk?")
        page.locator("#ask").click()
        assert "UNLOGGED_SHADOW_CASE" in page.locator("#answer").inner_text()
        page.get_by_role("button",name="Executive overview").click()
        out=ROOT/"final_submission"/"screenshots"/"06_live_demo.png"
        page.screenshot(path=str(out),full_page=True)
        assert not errors,errors
        browser.close()
        print("Static demo: 7 core assertions passed; browser page errors: 0")
finally:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill()
