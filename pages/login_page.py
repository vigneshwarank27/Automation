from playwright.sync_api import Page
from utils.config import config
from utils.helpers import wait_for_loader


class LoginPage:
    URL = config.BASE_URL

    def __init__(self, page: Page):
        self.page = page
        self.username_input = page.locator(
            "input[type='email'], input[name='email'], "
            "input[placeholder*='email' i], input[placeholder*='user' i], "
            "input[ng-model*='email' i], input[ng-model*='user' i]"
        ).first
        self.password_input = page.locator("input[type='password']").first
        # login_btn kept as attribute so TC003 can access it directly
        self.login_btn = page.locator(
            "button:has-text('Sign In'), button:has-text('Login'), "
            "button[type='submit'], input[type='submit']"
        ).first
        self.error_msg = page.locator(
            "[class*='error'], [class*='alert'], .toast, "
            "[class*='invalid'], [class*='danger']"
        ).first

    def navigate(self):
        self.page.goto(self.URL, wait_until="domcontentloaded", timeout=60_000)
        wait_for_loader(self.page)

    def login(self, username: str = config.USERNAME, password: str = config.PASSWORD):
        self.username_input.wait_for(state="visible", timeout=20_000)
        self.username_input.fill(username)
        self.password_input.fill(password)

        # Primary: press Enter in the password field — most reliable for AngularJS forms
        self.password_input.press("Enter")
        wait_for_loader(self.page)

        # Wait up to 8 s for the server to redirect away from login
        redirected = False
        try:
            self.page.wait_for_function(
                "() => !window.location.hash.includes('login')", timeout=8000
            )
            redirected = True
        except Exception:
            pass  # still on login page — fall through to button click

        if not redirected:
            self._click_first_visible_btn()
            wait_for_loader(self.page)

    def _click_first_visible_btn(self, timeout_each: int = 1000) -> bool:
        """Click the first visible Sign In / submit button, fast-failing on hidden ones."""
        candidates = self.page.locator(
            "button:has-text('Sign In'), button:has-text('Login'), "
            "button[type='submit'], input[type='submit']"
        )
        for i in range(candidates.count()):
            el = candidates.nth(i)
            try:
                el.wait_for(state="visible", timeout=timeout_each)
                el.click()
                return True
            except Exception:
                continue
        return False

    def is_logged_in(self) -> bool:
        """Return True once the URL hash moves away from #/login (up to 30 s)."""
        try:
            self.page.wait_for_function(
                "() => !window.location.hash.includes('login')",
                timeout=30_000,
            )
            return True
        except Exception:
            return False

    def get_error_text(self) -> str:
        try:
            self.error_msg.wait_for(state="visible", timeout=5000)
            return self.error_msg.inner_text()
        except Exception:
            return self.page.locator("body").inner_text()
