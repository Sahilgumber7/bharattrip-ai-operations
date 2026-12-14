"""Capture real local Streamlit views with Playwright for the submission."""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

PORT=8509
URL=f"http://localhost:{PORT}"
OUT=Path("final_submission/screenshots")
OUT.mkdir(parents=True,exist_ok=True)
process=subprocess.Popen([sys.executable,"-m","streamlit","run","app.py","--server.headless","true","--server.port",str(PORT),"--browser.gatherUsageStats","false"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        try:
            urllib.request.urlopen(URL,timeout=1)
            break
        except Exception:time.sleep(1)
    else:raise RuntimeError("Streamlit server did not start")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        page=browser.new_page(viewport={"width":1500,"height":1000},device_scale_factor=1)
        page.goto(URL,wait_until="networkidle",timeout=60000)
        page.get_by_text("759",exact=True).first.wait_for(timeout=60000)
        views=[("Executive Overview","01_executive_overview.png"),("Reconciliation Workbench","02_reconciliation_workbench.png"),("Case Investigation","03_case_investigation.png"),("Omnichannel Intake","04_omnichannel_intake.png"),("Operations Copilot","05_operations_copilot.png")]
        for label,name in views:
            page.get_by_text(label,exact=True).first.click()
            heading={"Executive Overview":"Observed workload and exceptions","Reconciliation Workbench":"Reconciliation Workbench","Case Investigation":"Case Investigation","Omnichannel Intake":"Omnichannel Intake Demonstration","Operations Copilot":"Grounded Operations Copilot"}[label]
            page.get_by_role("heading",name=heading).wait_for(timeout=30000)
            page.wait_for_timeout(3000)
            if label=="Executive Overview":page.wait_for_timeout(10000)
            if label=="Omnichannel Intake":
                page.get_by_label("Agent / sender (if known)").fill("Nomad Travel")
                page.get_by_label("Agent / sender (if known)").press("Tab")
                page.wait_for_timeout(1800)
                page.get_by_label("Incoming message").fill("Bhai refund ka kya hua? BLR-MAA wala. 2 hafte ho gaye, koi jawab nahi.")
                page.get_by_label("Incoming message").press("Tab")
                page.wait_for_timeout(2500)
            if label=="Operations Copilot":
                page.get_by_placeholder("Why is RF-1098 at risk?").fill("Why is RF-1098 at risk?")
                page.get_by_placeholder("Why is RF-1098 at risk?").press("Tab")
                page.wait_for_timeout(2500)
            page.wait_for_timeout(1000)
            page.screenshot(path=str(OUT/name),full_page=True)
        browser.close()
finally:
    process.terminate()
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:process.kill()
