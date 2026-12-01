#!/usr/bin/env python3
"""
Portfolio E2E Verification & Clean Screenshot Suite.
1. Validates JS syntax across all HTML modules using Node/Edge or Python browser eval.
2. Starts a local HTTP server from the repo root.
3. Navigates through Launchpad -> Staff ERP (Today, Checkin Sheet, Tickets PPV, Trips Studio)
   -> Client VIP Concierge (HM-DEMO-2026 Flights + Weather + Tour Voucher Modal)
   using headless Microsoft Edge and captures clean screenshots to docs/screenshots/.
"""
import functools
import http.server
import os
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options

ROOT = Path(__file__).resolve().parent.parent
SHOTS_DIR = ROOT / "docs" / "screenshots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)


def check_js_syntax():
    node_exe = "node"
    try:
        subprocess.run([node_exe, "--version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        print("Node.js not available, skipping offline node --check preflight.")
        return

    import re
    targets = [ROOT / "client-portal" / "index.html", ROOT / "staff-dashboard" / "index.html"] + sorted(
        (ROOT / "staff-dashboard" / "modules").glob("mod-*.html")
    )
    for fp in targets:
        html = fp.read_text(encoding="utf-8")
        scripts = re.findall(r"<script(?![^>]*src=)(?![^>]*type=[\"']text/plain[\"'])[^>]*>(.*?)</script>", html, re.DOTALL)
        combined = "\n".join(scripts)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(combined)
            tmp_path = tmp.name
        try:
            res = subprocess.run([node_exe, "--check", tmp_path], capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"JS syntax error in {fp.name}:\n{res.stderr}")
        finally:
            os.unlink(tmp_path)
    print(f"JS syntax verified via Node for all {len(targets)} HTML artifacts.")


def start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    check_js_syntax()
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    print(f"Serving portfolio repo at {base}")

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1440,920")
    opts.add_argument("--disable-gpu")
    driver = webdriver.Edge(options=opts)

    try:
        # 1. Landing Launchpad
        driver.get(f"{base}/index.html")
        time.sleep(1.5)
        assert "VoyageOps" in driver.title
        driver.save_screenshot(str(SHOTS_DIR / "landing_launchpad.png"))
        print("Captured landing_launchpad.png")

        # 2. Staff Dashboard ERP (Zero-login instant demo mode)
        driver.get(f"{base}/staff-dashboard/index.html")
        time.sleep(2.5)
        # Ensure we are auto-signed in as Elena Vance (Managing Director) without #login or #who blocking
        login_hidden = driver.execute_script("return document.getElementById('login').hidden;")
        who_open = driver.execute_script("var w=document.getElementById('who'); return w ? w.open : false;")
        assert login_hidden, "Expected portfolio mode to bypass Firebase login screen!"
        assert not who_open, "Expected auto-selected demo admin without blocking dialog!"
        assert "Elena" in driver.find_element(By.ID, "mecard").text
        driver.save_screenshot(str(SHOTS_DIR / "staff_command_center.png"))
        print("Captured staff_command_center.png")

        # 3. Verify Sidebar Wide/Narrow Toggle & Full-Width Check-ins (including Staff View!)
        w_wide = driver.execute_script("return document.querySelector('.side').getBoundingClientRect().width;")
        assert w_wide >= 220, f"Expected wide sidebar ~232px, got {w_wide}"
        driver.find_element(By.ID, "side-tog").click()
        time.sleep(0.4)
        w_narrow = driver.execute_script("return document.querySelector('.side').getBoundingClientRect().width;")
        assert w_narrow <= 76, f"Expected narrow sidebar ~68px, got {w_narrow}"

        driver.execute_script("go('checkins');")
        time.sleep(2.0)
        iframe = driver.execute_script("return MODS.tasks.el;")
        driver.switch_to.frame(iframe)
        # Verify BOTH Admin & Staff view spread full-width (zero 860px centered confinement!)
        sheet_btn = driver.find_element(By.CSS_SELECTOR, "[data-ci-view='sheet']")
        sheet_btn.click()
        time.sleep(0.8)
        sheet_w_admin = driver.execute_script("return document.querySelector('.ci-sheet-wrap').getBoundingClientRect().width;")
        assert sheet_w_admin >= 1150, f"Expected full-width Checkin Sheet in Admin mode, got {sheet_w_admin}"
        # Toggle As-Staff and verify #staff spreads across full panel width!
        as_staff = driver.find_elements(By.ID, "as-staff")
        if as_staff:
            as_staff[0].click()
            time.sleep(0.6)
            staff_w = driver.execute_script("return document.getElementById('staff').getBoundingClientRect().width;")
            assert staff_w >= 1150, f"Expected full-width #staff container, got {staff_w}"
            sheet_btn_s = driver.find_elements(By.CSS_SELECTOR, "#staff [data-ci-view='sheet']")
            if sheet_btn_s and sheet_btn_s[0].is_displayed():
                sheet_btn_s[0].click()
                time.sleep(0.6)
                staff_sheet_w = driver.execute_script("return document.querySelector('#staff .ci-sheet-wrap').getBoundingClientRect().width;")
                assert staff_sheet_w >= 1150, f"Expected full-width Checkin Sheet in Staff mode, got {staff_sheet_w}"
            driver.find_element(By.ID, "as-admin").click()
            time.sleep(0.6)
        sheet_text = driver.find_element(By.TAG_NAME, "body").text
        assert "CHECKIN SHEET" in sheet_text
        assert "Cancelled" in sheet_text
        driver.switch_to.default_content()
        driver.save_screenshot(str(SHOTS_DIR / "staff_checkin_sheet.png"))
        print(f"Captured staff_checkin_sheet.png (wide={w_wide}px, narrow={w_narrow}px, sheetW={sheet_w_admin}px)")
        # Restore wide sidebar for subsequent module captures
        driver.find_element(By.ID, "side-tog").click()
        time.sleep(0.4)

        # 4. Tickets Multi-Currency & PPV
        driver.execute_script("go('tickets');")
        time.sleep(1.5)
        iframe_tk = driver.execute_script("return MODS.tickets.el;")
        driver.switch_to.frame(iframe_tk)
        tk_text = driver.find_element(By.TAG_NAME, "body").text
        assert "Julian Sterling" in tk_text
        driver.switch_to.default_content()
        driver.save_screenshot(str(SHOTS_DIR / "staff_tickets_currency.png"))
        print("Captured staff_tickets_currency.png")

        # 5. Trips & Concierge AI Studio + Live Simulator
        driver.execute_script("go('trips');")
        time.sleep(2.5)
        iframe_tr = driver.execute_script("return MODS.trips.el;")
        driver.switch_to.frame(iframe_tr)
        # Click the HM-DEMO-2026 demo trip card so editor + phone preview populate cleanly
        demo_cards = driver.find_elements(By.CSS_SELECTOR, "[data-edit-trip]")
        assert len(demo_cards) >= 1, "Expected seeded HM-DEMO-2026 trip card!"
        demo_cards[0].click()
        time.sleep(2.0)
        driver.switch_to.default_content()
        driver.save_screenshot(str(SHOTS_DIR / "staff_trips_studio.png"))
        print("Captured staff_trips_studio.png")

        # 6. Client VIP Concierge Portal (HM-DEMO-2026)
        driver.set_window_size(1280, 920)
        driver.get(f"{base}/client-portal/index.html?trip=HM-DEMO-2026")
        time.sleep(3.0)
        portal_text = driver.find_element(By.TAG_NAME, "body").text
        assert "Swiss Alpine & Lake Lucerne Retreat" in portal_text
        assert "sterling" in portal_text.lower()
        driver.save_screenshot(str(SHOTS_DIR / "client_portal_overview.png"))
        print("Captured client_portal_overview.png")

        # Click Flights panel card -> verify connecting flights, duration & weather card
        driver.execute_script("document.querySelector('.panel-card[data-sheet=\"flights\"]').click();")
        time.sleep(1.5)
        flights_text = driver.find_element(By.TAG_NAME, "body").text
        assert "LX 155" in flights_text and "LX 2804" in flights_text
        driver.save_screenshot(str(SHOTS_DIR / "client_portal_flights.png"))
        print("Captured client_portal_flights.png")

        # Return to overview -> open Tours sheet -> click Tour card with voucher -> capture Voucher Modal!
        driver.execute_script("document.querySelectorAll('.btn-sheet-back').forEach(b=>b.click());")
        time.sleep(0.5)
        driver.execute_script("document.querySelector('.panel-card[data-sheet=\"tours\"]').click();")
        time.sleep(1.0)
        voucher_cards = driver.find_elements(By.CSS_SELECTOR, ".tour-card-clickable[data-tour-idx]")
        assert len(voucher_cards) >= 1, "Expected clickable Tour Voucher card in demo portal!"
        voucher_cards[0].click()
        time.sleep(1.0)
        assert driver.find_element(By.ID, "voucher-viewer-modal").is_displayed()
        driver.save_screenshot(str(SHOTS_DIR / "client_portal_voucher_modal.png"))
        print("Captured client_portal_voucher_modal.png")

        print("\nALL E2E PORTFOLIO CHECKS PASSED!")
    finally:
        driver.quit()
        httpd.shutdown()


if __name__ == "__main__":
    main()
