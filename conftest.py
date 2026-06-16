import os
import logging
from datetime import datetime

import pytest
from playwright.sync_api import Page

from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from utils.config import config

# ── Logging setup ─────────────────────────────────────────────────────────────
_log_dir = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(_log_dir, exist_ok=True)
_log_file = os.path.join(_log_dir, f"test_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(_log_file, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("runloyal")
log.info("=" * 70)
log.info("RunLoyal Automation Suite — session started")
log.info("Log file: %s", _log_file)
log.info("BASE_URL : %s", config.BASE_URL)
log.info("USERNAME : %s", config.USERNAME)
log.info("HEADLESS : %s | SLOW_MO: %s ms", config.HEADLESS, config.SLOW_MO)
log.info("=" * 70)


# ── Browser launch options ────────────────────────────────────────────────────
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1440, "height": 900},
        "record_video_dir": "reports/videos/",
        "record_video_size": {"width": 1440, "height": 900},
    }


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "headless": config.HEADLESS,
        "slow_mo": config.SLOW_MO,
        "args": [
            "--start-maximized",
            "--disable-blink-features=AutomationControlled",
        ],
        "channel": "chrome",
    }


# ── Logged-in page fixture ─────────────────────────────────────────────────────
@pytest.fixture
def logged_in_page(page: Page) -> Page:
    login = LoginPage(page)
    max_attempts = 2
    for attempt in range(1, max_attempts + 1):
        log.info("FIXTURE | logged_in_page | attempt %d/%d — navigating to login page",
                 attempt, max_attempts)
        try:
            login.navigate()
        except Exception as exc:
            log.error("FIXTURE | logged_in_page | navigate failed: %s", exc)
            if attempt == max_attempts:
                raise
            continue

        log.info("FIXTURE | logged_in_page | attempting login as %s", config.USERNAME)
        try:
            login.login()
        except Exception as exc:
            log.error("FIXTURE | logged_in_page | login() raised: %s", exc)

        result = login.is_logged_in()
        if result:
            log.info("FIXTURE | logged_in_page | login SUCCESS on attempt %d", attempt)
            return page

        url = page.url
        page_text = page.locator("body").inner_text()[:300]
        log.error("FIXTURE | logged_in_page | login FAILED (attempt %d) — URL: %s",
                  attempt, url)
        log.error("FIXTURE | logged_in_page | page text: %s", page_text)

    assert False, "Login fixture: failed to authenticate after 2 attempts"


# ── Appointments page fixture ──────────────────────────────────────────────────
@pytest.fixture
def appointments_page(logged_in_page: Page) -> Page:
    log.info("FIXTURE | appointments_page | navigating to Appointments section")
    dashboard = DashboardPage(logged_in_page)
    dashboard.goto_appointments()
    log.info("FIXTURE | appointments_page | navigation complete")
    return logged_in_page


# ── Per-test hooks ─────────────────────────────────────────────────────────────
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    log.info("-" * 70)
    log.info("START  | %s", item.nodeid)
    yield
    log.info("END    | %s", item.nodeid)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        if report.passed:
            log.info("RESULT | PASS | %s", item.nodeid)
        elif report.failed:
            log.error("RESULT | FAIL | %s", item.nodeid)
            if report.longreprtext:
                for line in report.longreprtext.splitlines()[-15:]:
                    log.error("       | %s", line)

            # Screenshot on failure (guard against already-closed page)
            page: Page = (
                item.funcargs.get("page")
                or item.funcargs.get("logged_in_page")
                or item.funcargs.get("appointments_page")
            )
            if page:
                try:
                    from utils.helpers import take_screenshot
                    path = take_screenshot(page, f"FAIL_{item.name}")
                    log.error("SCREENSHOT | %s", path)
                except Exception:
                    log.warning("SCREENSHOT | skipped — page already closed")
        elif report.skipped:
            log.warning("RESULT | SKIP | %s", item.nodeid)

    elif report.when == "setup" and report.failed:
        log.error("SETUP FAILED | %s | %s", item.nodeid,
                  str(report.longrepr).splitlines()[-1] if report.longrepr else "")


# ── Session summary ────────────────────────────────────────────────────────────
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    passed  = len(terminalreporter.stats.get("passed",  []))
    failed  = len(terminalreporter.stats.get("failed",  []))
    error   = len(terminalreporter.stats.get("error",   []))
    skipped = len(terminalreporter.stats.get("skipped", []))
    total   = passed + failed + error + skipped
    log.info("=" * 70)
    log.info("SESSION SUMMARY  total=%d  passed=%d  failed=%d  error=%d  skipped=%d",
             total, passed, failed, error, skipped)
    log.info("Exit status: %s", exitstatus)
    log.info("Log written to: %s", _log_file)
    log.info("=" * 70)
