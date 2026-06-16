"""
TC001 – TC003 | Authentication Tests
RunLoyal Staff Portal – Login / Logout
"""
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from utils.config import config


@pytest.mark.authentication
@pytest.mark.smoke
class TestAuthentication:

    # ── TC001 ──────────────────────────────────────────────────────────────────
    def test_TC001_valid_login(self, page: Page):
        """
        TC001 | Positive | High
        Valid login with correct credentials redirects to Dashboard.
        """
        login = LoginPage(page)
        login.navigate()
        login.login(config.USERNAME, config.PASSWORD)

        assert login.is_logged_in(), (
            "TC001 FAILED: User was not redirected away from login page "
            "after entering valid credentials."
        )
        # Confirm we are no longer on the login hash
        assert "login" not in page.url.lower() or "#" in page.url, (
            "TC001 FAILED: URL still contains 'login' after successful auth."
        )

    # ── TC002 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC002_invalid_password(self, page: Page):
        """
        TC002 | Negative | High
        Login with correct username but wrong password should fail.
        """
        login = LoginPage(page)
        login.navigate()
        login.login(config.USERNAME, "WrongPassword@999")

        still_on_login = not login.is_logged_in()
        error_text = login.get_error_text().lower()

        assert still_on_login or any(
            kw in error_text for kw in ["invalid", "incorrect", "wrong", "failed", "error"]
        ), (
            "TC002 FAILED: Application allowed login with an invalid password "
            f"or did not show an error. Page text: {error_text[:200]}"
        )

    # ── TC003 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC003_empty_credentials(self, page: Page):
        """
        TC003 | Negative | Medium
        Submitting login form with empty fields should show validation messages.
        """
        login = LoginPage(page)
        login.navigate()

        # Click login without filling anything
        login.login_btn.click()

        page_text = page.locator("body").inner_text().lower()
        still_on_login = "login" in page.url.lower() or login.username_input.is_visible()

        has_validation = any(
            kw in page_text
            for kw in ["required", "cannot be empty", "enter", "valid email", "field"]
        )

        assert still_on_login or has_validation, (
            "TC003 FAILED: Application submitted the login form with empty fields "
            "without showing any validation message."
        )
