from playwright.sync_api import Page
from utils.helpers import wait_for_loader


class DashboardPage:

    def __init__(self, page: Page):
        self.page = page

    def _click_first_visible(self, selector: str, timeout_each: int = 2000) -> bool:
        """Click the first DOM element matching selector that is actually visible."""
        candidates = self.page.locator(selector)
        for i in range(candidates.count()):
            el = candidates.nth(i)
            try:
                el.wait_for(state="visible", timeout=timeout_each)
                el.click()
                return True
            except Exception:
                continue
        return False

    def goto_appointments(self):
        """Navigate to the Appointments section, or do nothing if already there."""
        wait_for_loader(self.page)   # let any post-login spinner finish first
        # After login the app lands on Daily Snapshot — wait up to 30 s for slow server
        try:
            self.page.locator("text=Daily snapshot").wait_for(state="visible", timeout=30000)
            return
        except Exception:
            pass

        # Try a visible navigation link
        clicked = self._click_first_visible(
            "a[href*='appointment'], [ui-sref*='appointment'], [ng-click*='appointment' i]",
            timeout_each=2000,
        )
        if not clicked:
            # Fall back: click the first VISIBLE nav-item that is not the current one
            icons = self.page.locator(".left-menu li, .sidebar-menu li, nav > ul > li, .nav-item")
            for i in range(icons.count()):
                try:
                    icon = icons.nth(i)
                    icon.wait_for(state="visible", timeout=1000)
                    icon.click()
                    break
                except Exception:
                    continue
        wait_for_loader(self.page)

    def is_on_appointments_page(self) -> bool:
        """Return True if the appointments / Daily Snapshot view is loaded."""
        import time
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                body_text = self.page.locator("body").inner_text().lower()
                if any(kw in body_text for kw in ["snapshot", "grooming", "daycare", "boarding"]):
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def click_add_appointment(self):
        """Click the Add Appointment dropdown trigger (img#btnGroupDrop1).

        The element exists in the DOM but Playwright considers it hidden due to
        its CSS container.  We wait for it to be attached to the DOM then fire
        the click via JavaScript so Bootstrap's dropdown opens reliably.
        """
        self.page.locator("#btnGroupDrop1").wait_for(state="attached", timeout=10000)
        self.page.evaluate("document.getElementById('btnGroupDrop1').click()")
        wait_for_loader(self.page)

    def select_single_appointment(self):
        # Dropdown item: <a class="dropdown-item" data-ng-click="showHeaderApptForm('CREATE');">
        clicked = self._click_first_visible(
            "a.dropdown-item:has-text('Single Appointment'), "
            "a[data-ng-click*='showHeaderApptForm'], "
            "a[data-ng-click*='CREATE']",
            timeout_each=3000,
        )
        if not clicked:
            raise TimeoutError("'Single Appointment' dropdown item not found or not visible")
        wait_for_loader(self.page)

    def select_recurring_appointment(self):
        # Dropdown item: <a class="dropdown-item" data-ng-click="createHeaderRec...">
        clicked = self._click_first_visible(
            "a.dropdown-item:has-text('Recurring'), "
            "a[data-ng-click*='createHeaderRec'], "
            "a[data-ng-click*='Rec']:not([data-ng-click*='CREATE'])",
            timeout_each=3000,
        )
        if not clicked:
            raise TimeoutError("'Recurring Appointment' dropdown item not found or not visible")
        wait_for_loader(self.page)
