import os
import time
from datetime import datetime
from playwright.sync_api import Page, expect


def take_screenshot(page: Page, name: str) -> str:
    """Save a screenshot and return the file path."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(
        os.path.dirname(__file__), "..", "screenshots", f"{name}_{ts}.png"
    )
    page.screenshot(path=path, full_page=True)
    return path


def wait_for_url_hash(page: Page, hash_fragment: str, timeout: int = 15000):
    """Wait until the URL contains a given hash fragment."""
    page.wait_for_function(
        f"() => window.location.hash.includes('{hash_fragment}')",
        timeout=timeout,
    )


def wait_for_loader(page: Page, timeout: int = 15000):
    """Wait for any visible loading spinner to disappear."""
    try:
        loader = page.locator(".loading, .spinner, [class*='loader'], [class*='loading']")
        if loader.count() > 0:
            loader.first.wait_for(state="hidden", timeout=timeout)
    except Exception:
        pass
    time.sleep(0.5)


def assert_toast_or_text(page: Page, *keywords: str):
    """Assert that a toast/snackbar or visible text contains one of the keywords."""
    selectors = [
        ".toast", ".snackbar", ".alert", "[class*='notification']",
        "[class*='toast']", "[class*='snack']", "[class*='message']",
        ".modal-body", ".error-msg", "[class*='error']",
    ]
    combined = page.locator(", ".join(selectors))
    try:
        combined.first.wait_for(state="visible", timeout=8000)
        visible_text = page.locator("body").inner_text()
        for kw in keywords:
            if kw.lower() in visible_text.lower():
                return True
    except Exception:
        pass
    # fallback: just check full page text
    visible_text = page.locator("body").inner_text()
    for kw in keywords:
        if kw.lower() in visible_text.lower():
            return True
    return False


def get_future_date_str(offset_days: int = 1) -> str:
    """Return a date string 'YYYY-MM-DD' offset from today."""
    from datetime import date, timedelta
    return (date.today() + timedelta(days=offset_days)).strftime("%Y-%m-%d")
