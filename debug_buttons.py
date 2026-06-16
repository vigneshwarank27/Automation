import time, os
from playwright.sync_api import sync_playwright
from utils.config import config

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False, slow_mo=300)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # --- login ---
    page.goto(config.BASE_URL, wait_until="domcontentloaded", timeout=60000)
    page.locator("input[type='email']").first.wait_for(state="visible", timeout=15000)
    page.locator("input[type='email']").first.fill(config.USERNAME)
    page.locator("input[type='password']").first.fill(config.PASSWORD)
    page.locator("input[type='password']").first.press("Enter")

    # wait up to 30 s for redirect
    for _ in range(30):
        time.sleep(1)
        if "login" not in page.url:
            break
    print("URL after login:", page.url)

    time.sleep(3)  # let dashboard settle

    # --- take screenshot ---
    shot = os.path.join("screenshots", "debug_dashboard.png")
    page.screenshot(path=shot, full_page=False)
    print("Screenshot saved:", shot)

    # --- dump EVERY button, anchor, and ng-click in the top header ---
    header_els = page.evaluate("""() => {
        const header = document.querySelector('header, nav, [class*="header"], [class*="navbar"], [class*="top-bar"], [class*="topbar"]');
        const scope = header || document.body;
        const els = [...scope.querySelectorAll('button, a, [ng-click], li')];
        return els.map(e => ({
            tag: e.tagName,
            text: (e.innerText || e.textContent || '').trim().slice(0, 80),
            title: e.title || '',
            ngClick: e.getAttribute('ng-click') || '',
            uiSref: e.getAttribute('ui-sref') || '',
            href: e.getAttribute('href') || '',
            cls: (e.className || '').toString().slice(0, 100),
            visible: e.offsetParent !== null
        }));
    }""")

    print(f"\n=== Header/Nav elements ({len(header_els)}) ===")
    for el in header_els:
        if el["visible"]:
            print("VISIBLE |", el)

    # --- also dump anything with "appointment" anywhere ---
    appt_els = page.evaluate("""() => {
        const all = [...document.querySelectorAll('*')];
        return all.filter(e => {
            const t = (e.getAttribute('ng-click') || e.getAttribute('ui-sref') ||
                       e.getAttribute('title') || e.getAttribute('class') || '').toLowerCase();
            return t.includes('appointment') || t.includes('appt');
        }).map(e => ({
            tag: e.tagName,
            text: (e.innerText || '').trim().slice(0, 60),
            title: e.title,
            ngClick: e.getAttribute('ng-click') || '',
            uiSref: e.getAttribute('ui-sref') || '',
            cls: (e.className || '').toString().slice(0, 100),
            visible: e.offsetParent !== null
        }));
    }""")

    print(f"\n=== Elements with 'appointment' in attrs ({len(appt_els)}) ===")
    for el in appt_els:
        print(el)

    input("\nPress Enter to close browser...")
    browser.close()
