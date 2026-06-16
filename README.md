# RunLoyal Staff Portal – Playwright Automation Suite

## Project Structure

```
runloyal_automation/
│
├── pages/                        # Page Object Models
│   ├── login_page.py             # Login page interactions
│   ├── dashboard_page.py         # Dashboard & navigation
│   └── appointment_panel.py      # Appointment scheduling panel
│
├── tests/                        # Test files (30 test cases)
│   ├── test_01_authentication.py # TC001–TC003  Login tests
│   ├── test_02_navigation_appointment.py  # TC004–TC009
│   ├── test_03_boarding.py       # TC010–TC018  Boarding workflow
│   └── test_04_addons_completion_misc.py  # TC019–TC030
│
├── utils/
│   ├── config.py                 # Environment config loader
│   └── helpers.py                # Shared utility functions
│
├── reports/                      # Auto-generated HTML reports & videos
├── screenshots/                  # Auto-captured on test failure
├── .env                          # Credentials & settings (edit here)
├── conftest.py                   # Pytest fixtures & browser setup
├── pytest.ini                    # Pytest configuration
├── requirements.txt              # Python dependencies
└── run_tests.sh                  # One-click run script
```

---

## Prerequisites

- Python 3.10+
- Google Chrome installed on your machine
- pip

---

## Setup (One Time)

```bash
cd runloyal_automation

# Install Python packages
pip install -r requirements.txt

# Install Playwright Chrome
playwright install chromium
```

---

## Running Tests

### Run all 30 test cases
```bash
./run_tests.sh
# or directly:
pytest -v
```

### Run by tag / module
```bash
./run_tests.sh smoke          # Critical path only (TC001, TC004, TC005, TC023)
./run_tests.sh authentication # TC001–TC003
./run_tests.sh boarding       # TC010–TC018
./run_tests.sh addons         # TC019–TC022
```

### Run a single test by ID
```bash
./run_tests.sh TC013
# or:
pytest -k "TC013" -v
```

### Run in headless mode (no browser window)
```bash
./run_tests.sh headless
# or:
HEADLESS=true pytest -v
```

### Run negative tests only
```bash
pytest -m negative -v
```

---

## Configuration

Edit `.env` to change credentials, URL, or browser settings:

```
BASE_URL=https://uat2.runloyal.com/suitepaws/V1_154_20260610_01.html#!/login
USERNAME=gowtham+test3234@runloyal.com
PASSWORD=a12345678
HEADLESS=false       # true = no browser window
SLOW_MO=300          # ms delay between actions (increase for slower machines)
```

---

## Reports

After each run:
- **HTML Report** → `reports/report.html` (open in any browser)
- **Screenshots** → `screenshots/` (auto-captured on failures)
- **Videos** → `reports/videos/` (recorded for every test run)

---

## Test Coverage

| Module                  | TCs         | Priority |
|-------------------------|-------------|----------|
| Authentication          | TC001–TC003 | High/Medium |
| Navigation              | TC004       | High     |
| Appointment – Single    | TC005–TC009 | High/Medium |
| Boarding (Steps 1–6)    | TC010–TC018 | High/Medium |
| Add-on Services         | TC019–TC022 | High/Medium |
| Appointment Completion  | TC023–TC026 | High/Medium |
| Invoice                 | TC027       | High     |
| Recurring Appointment   | TC028       | Medium   |
| Pet Health & Compliance | TC029       | High     |
| Miscellaneous           | TC030       | Low      |

---

## Markers Reference

| Marker           | Description                  |
|------------------|------------------------------|
| `smoke`          | Critical path – run first    |
| `regression`     | Full suite                   |
| `authentication` | Login tests                  |
| `navigation`     | Navigation tests             |
| `appointment`    | Appointment creation         |
| `boarding`       | Boarding workflow            |
| `addons`         | Add-on service tests         |
| `invoice`        | Invoice tests                |
| `negative`       | Validation/error path tests  |
