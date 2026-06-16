#!/bin/bash
# ============================================================
#  RunLoyal Automation – Setup & Run Script
#  Usage:
#    ./run_tests.sh             → run all tests
#    ./run_tests.sh smoke       → run only smoke tests
#    ./run_tests.sh boarding    → run only boarding tests
#    ./run_tests.sh TC001       → run a single test by ID
#    ./run_tests.sh headless    → run all tests headlessly
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo "=============================================="
echo "  RunLoyal Staff Portal – Automation Suite"
echo "=============================================="
echo ""

# ── 1. Install Python dependencies ────────────────────────────────────────────
echo "[1/3] Installing Python dependencies..."
pip install -r requirements.txt --quiet

# ── 2. Install Playwright browsers ────────────────────────────────────────────
echo "[2/3] Installing Playwright Chrome browser..."
playwright install chromium
playwright install-deps chromium 2>/dev/null || true

# ── 3. Create report directory ────────────────────────────────────────────────
mkdir -p reports screenshots reports/videos

echo "[3/3] Starting test run..."
echo ""

# ── 4. Parse arguments ────────────────────────────────────────────────────────
ARG="${1:-all}"

case "$ARG" in
  smoke)
    echo "▶  Running SMOKE tests only..."
    pytest -m smoke -v --html=reports/report.html --self-contained-html
    ;;
  regression)
    echo "▶  Running REGRESSION suite..."
    pytest -v --html=reports/report.html --self-contained-html
    ;;
  authentication)
    echo "▶  Running AUTHENTICATION tests..."
    pytest tests/test_01_authentication.py -v --html=reports/report.html --self-contained-html
    ;;
  boarding)
    echo "▶  Running BOARDING tests..."
    pytest tests/test_03_boarding.py -v --html=reports/report.html --self-contained-html
    ;;
  addons)
    echo "▶  Running ADD-ON SERVICES tests..."
    pytest -m addons -v --html=reports/report.html --self-contained-html
    ;;
  headless)
    echo "▶  Running ALL tests in HEADLESS mode..."
    HEADLESS=true pytest -v --html=reports/report.html --self-contained-html
    ;;
  TC*)
    echo "▶  Running single test: $ARG"
    pytest -k "$ARG" -v --html=reports/report.html --self-contained-html
    ;;
  all|*)
    echo "▶  Running ALL 30 test cases..."
    pytest -v --html=reports/report.html --self-contained-html
    ;;
esac

echo ""
echo "=============================================="
echo "  Run complete. HTML report:"
echo "  $SCRIPT_DIR/reports/report.html"
echo "  Screenshots (failures):"
echo "  $SCRIPT_DIR/screenshots/"
echo "=============================================="
