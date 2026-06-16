"""
Diagnostic: dump every clickable element visible on the Daily Snapshot page
so we can find the exact selector for 'Add Appointment / Single / Recurring'.
"""
import time
from playwright.sync_api import sync_playwright
from utils.config import config

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=False, slow_mo=300)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # --- login ---
    page.goto(config.BASE_URL, wait_until="domcontentloaded", timeout=60000)
    page.locator("input[type='email']").first.fill(config.USERNAME)
    page.locator("input[type='password']").first.fill(config.PASSWORD)
    page.locator("input[type='password']").first.press("Enter")

    # wait for Daily Snapshot
    for _ in range(30):
        time.sleep(1)
        if "login" not in page.url:
            break
    time.sleep(3)
    print("URL after login:", page.url)

    # --- dump ALL visible elements that could be clickable ---
    elements = page.evaluate("""() => {
        const tags = ['button', 'a', 'div', 'span', 'li', 'input'];
        let results = [];
        tags.forEach(tag => {
            document.querySelectorAll(tag).forEach(el => {
                const rect = el.getBoundingClientRect();
                const style = window.getComputedStyle(el);
                const isVisible = rect.width > 0 && rect.height > 0
                    && style.display !== 'none'
                    && style.visibility !== 'hidden'
                    && style.opacity !== '0';
                const text = (el.innerText || el.textContent || '').trim().slice(0, 60);
                const hasAppointment = (
                    text.toLowerCase().includes('appointment') ||
                    text.toLowerCase().includes('single') ||
                    text.toLowerCase().includes('recurring') ||
                    (el.getAttribute('title') || '').toLowerCase().includes('appointment') ||
                    (el.getAttribute('ng-click') || '').toLowerCase().includes('appointment') ||
                    (el.className || '').toString().toLowerCase().includes('appointment')
                );
                if (isVisible && hasAppointment) {
                    results.push({
                        tag: el.tagName,
                        text: text,
                        title: el.getAttribute('title') || '',
                        ngClick: el.getAttribute('ng-click') || '',
                        uiSref: el.getAttribute('ui-sref') || '',
                        cls: (el.className || '').toString().slice(0, 80),
                        id: el.id || '',
                        type: el.getAttribute('type') || '',
                        rect: { x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) }
                    });
                }
            });
        });
        return results;
    }""")

    print(f"\n=== Visible elements related to 'appointment/single/recurring' ({len(elements)}) ===")
    for el in elements:
        print(el)

    # --- also dump the full btn-group structure ---
    btn_group = page.evaluate("""() => {
        const div = document.querySelector("[title='Add Appointment']");
        if (!div) return "NOT FOUND: [title='Add Appointment']";
        return {
            outerHTML: div.outerHTML.slice(0, 800),
            children: [...div.children].map(c => ({
                tag: c.tagName,
                text: (c.innerText||'').trim().slice(0,60),
                cls: (c.className||'').toString().slice(0,80),
                ngClick: c.getAttribute('ng-click')||'',
                rect: (() => { const r=c.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)}; })()
            }))
        };
    }""")
    print("\n=== [title='Add Appointment'] structure ===")
    print(btn_group)

    input("\nPress Enter to close...")
    browser.close()
