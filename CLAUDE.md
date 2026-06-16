# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies (one-time)
pip install -r requirements.txt
playwright install chromium

# Run all 30 tests
pytest -v

# Run a single test by ID
pytest -k "TC013" -v

# Run by marker
pytest -m smoke -v
pytest -m boarding -v
pytest -m "authentication or navigation" -v

# Run in headless mode
$env:HEADLESS="true"; pytest -v

# Run with slower interactions (debugging)
$env:SLOW_MO="800"; pytest -v
```

Reports are written to `reports/report.html`, screenshots to `screenshots/`, and videos to `reports/videos/` automatically.

## Architecture

This suite uses **Page Object Model (POM)** with `pytest-playwright`. Three layers:

**Pages** (`pages/`) — encapsulate all locators and UI interactions. Each page class takes a `Page` object in `__init__`, stores locators as attributes, and exposes action/assertion methods. Locators are intentionally broad (multiple fallback selectors chained with commas) because the AngularJS app uses inconsistent `ng-model`/`ui-sref` attributes.

**Tests** (`tests/`) — four files, each corresponding to a feature area (TC001–TC003, TC004–TC009, TC010–TC018, TC019–TC030). Tests use `conftest.py` fixtures to avoid re-implementing login/navigation. Shared setup logic within a test file is extracted as module-level helper functions (e.g. `open_boarding_for_buddy`, `reach_boarding_with_dates`).

**Utils** (`utils/`) — `config.py` holds all environment values loaded from `.env`; `helpers.py` has three reusable wait/assertion primitives (`wait_for_loader`, `wait_for_url_hash`, `assert_toast_or_text`).

## Key Fixtures (conftest.py)

| Fixture | Scope | What it does |
|---|---|---|
| `browser_type_launch_args` | session | Sets headless, slow_mo, uses installed Chrome (`channel: "chrome"`) |
| `browser_context_args` | session | Sets 1440×900 viewport + video recording |
| `logged_in_page` | function | Navigates to BASE_URL and logs in; returns authenticated `Page` |
| `appointments_page` | function | Builds on `logged_in_page`, then navigates to Appointments section |

The `pytest_runtest_makereport` hook auto-captures a screenshot on any test failure.

## Configuration

All tunable values live in `.env` and are accessed via `utils/config.py`:

- `BASE_URL`, `USERNAME`, `PASSWORD` — target environment credentials
- `HEADLESS` — `false` by default (browser window visible)
- `SLOW_MO` — 300ms default; increase to 800–1200ms when debugging flaky interactions
- `config.SEARCH_NAME` (`"gowtham"`) and `config.PET_NAME` (`"Buddy"`) are hardcoded in `config.py`, not `.env`

## Locator Strategy

The app is AngularJS with hash-based routing (`#!/login`, `#!/appointments`). Locators use comma-separated fallback chains, e.g.:

```python
page.locator("input[type='email'], input[ng-model*='email' i], input[placeholder*='user' i]").first
```

Hash-based navigation is verified with `page.wait_for_function("() => window.location.hash.includes('appointment')")` rather than `expect(page).to_have_url()`.

When adding new page interactions, prefer `wait_for_loader(page)` after any click that triggers a network request or spinner, and use `assert_toast_or_text(page, *keywords)` for toast/snackbar assertions.

## Test Markers

`smoke`, `regression`, `authentication`, `navigation`, `appointment`, `boarding`, `addons`, `invoice`, `negative` — all declared in `pytest.ini`. Add `@pytest.mark.negative` to any test covering an error/validation path.
