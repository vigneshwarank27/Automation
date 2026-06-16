"""
TC004 – TC009 | Navigation & Appointment Panel Tests
RunLoyal Staff Portal
"""
import pytest
from playwright.sync_api import Page
from pages.dashboard_page import DashboardPage
from pages.appointment_panel import AppointmentPanel
from utils.config import config


@pytest.mark.navigation
@pytest.mark.smoke
class TestNavigation:

    # ── TC004 ──────────────────────────────────────────────────────────────────
    def test_TC004_navigate_to_appointments(self, logged_in_page: Page):
        """
        TC004 | Positive | High
        Clicking the 3rd left-menu icon opens the Appointments page.
        """
        dashboard = DashboardPage(logged_in_page)
        dashboard.goto_appointments()

        assert dashboard.is_on_appointments_page(), (
            "TC004 FAILED: URL did not change to the Appointments section "
            "after clicking the 3rd navigation icon."
        )
        # Bonus: snapshot / section text visible
        page_text = logged_in_page.locator("body").inner_text().lower()
        assert any(kw in page_text for kw in ["appointment", "snapshot", "grooming", "daycare"]), (
            "TC004 FAILED: Appointments page loaded but expected section headers "
            "(Grooming / Daycare / Snapshot) were not found."
        )


@pytest.mark.appointment
class TestAppointmentPanel:

    # ── TC005 ──────────────────────────────────────────────────────────────────
    def test_TC005_open_single_appointment_panel(self, appointments_page: Page):
        """
        TC005 | Positive | High
        'Add Appointment → Single Appointment' opens the scheduling panel.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_single_appointment()

        panel = AppointmentPanel(appointments_page)
        assert panel.search_input.is_visible(), (
            "TC005 FAILED: Single appointment panel did not open — "
            "search bar is not visible."
        )

    # ── TC006 ──────────────────────────────────────────────────────────────────
    def test_TC006_search_owner_returns_results(self, appointments_page: Page):
        """
        TC006 | Positive | High
        Searching 'gowtham' returns a list of pet-owner records.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_single_appointment()

        panel = AppointmentPanel(appointments_page)
        panel.search_owner(config.SEARCH_NAME)

        count = panel.get_search_result_count()
        assert count > 0, (
            f"TC006 FAILED: Search for '{config.SEARCH_NAME}' returned 0 results. "
            "Expected at least one pet-owner record."
        )

    # ── TC007 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC007_search_no_matching_owner(self, appointments_page: Page):
        """
        TC007 | Negative | Medium
        Searching a non-existent name returns zero results / prompt message.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_single_appointment()

        panel = AppointmentPanel(appointments_page)
        panel.search_owner("xyzabc123_no_match")

        count = panel.get_search_result_count()
        page_text = appointments_page.locator("body").inner_text().lower()
        no_results_msg = any(
            kw in page_text
            for kw in ["no record", "not found", "no result", "search for", "add a new"]
        )

        assert count == 0 or no_results_msg, (
            "TC007 FAILED: Search with a non-existent name still returned records "
            "or did not show a 'no results' message."
        )

    # ── TC008 ──────────────────────────────────────────────────────────────────
    def test_TC008_select_owner_shows_service_types(self, appointments_page: Page):
        """
        TC008 | Positive | High
        Selecting an owner shows service categories and pet list.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_single_appointment()

        panel = AppointmentPanel(appointments_page)
        panel.search_owner(config.SEARCH_NAME)
        panel.select_owner_by_index(0)

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "individual" in page_text, (
            "TC008 FAILED: 'Individual Services' option not found after selecting owner."
        )
        assert any(dog in page_text for dog in ["buddy", "cutie", "sam"]), (
            "TC008 FAILED: Expected dog names (Buddy / Cutie / Sam) not visible after owner selection."
        )

    # ── TC009 ──────────────────────────────────────────────────────────────────
    def test_TC009_select_pet_shows_services(self, appointments_page: Page):
        """
        TC009 | Positive | High
        Selecting a dog shows the available service options on the right panel.
        Excel step 1: Select 'Individual Services' radio, then check Buddy.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_single_appointment()

        panel = AppointmentPanel(appointments_page)
        panel.search_owner(config.SEARCH_NAME)
        panel.select_owner_by_index(0)

        # Select Individual Services radio (Excel TC009 step 1)
        try:
            panel.individual_services.wait_for(state="visible", timeout=5000)
            if not panel.individual_services.is_checked():
                panel.individual_services.check()
        except Exception:
            pass  # may already be selected by default

        panel.select_pet_by_name(config.PET_NAME)

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "boarding" in page_text, (
            "TC009 FAILED: 'Boarding' service option not visible after selecting Buddy."
        )
        assert any(svc in page_text for svc in ["daycare", "meet", "camp"]), (
            "TC009 FAILED: Other service options (Daycare / Meet And Greet / Camp) not visible."
        )
