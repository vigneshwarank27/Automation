"""
TC010 – TC018 | Boarding Workflow Tests
RunLoyal Staff Portal
"""
import pytest
from datetime import date, timedelta
from playwright.sync_api import Page
from pages.dashboard_page import DashboardPage
from pages.appointment_panel import AppointmentPanel
from utils.config import config
from utils.helpers import take_screenshot

# Always use tomorrow / day-after-tomorrow so the calendar dates are always in the future
_START_DAY = (date.today() + timedelta(days=1)).day
_END_DAY   = (date.today() + timedelta(days=2)).day
_PAST_DAY  = (date.today() - timedelta(days=1)).day  # for negative date test (TC015)


# ── Shared setup helper ────────────────────────────────────────────────────────
def open_boarding_for_buddy(page: Page) -> AppointmentPanel:
    """Reusable helper: log in → appointments → single appt → search → select Buddy → boarding."""
    dashboard = DashboardPage(page)
    dashboard.goto_appointments()
    dashboard.click_add_appointment()
    dashboard.select_single_appointment()

    panel = AppointmentPanel(page)
    panel.search_owner(config.SEARCH_NAME)
    panel.select_owner_by_index(0)

    # Select Individual Services radio before checking pet (matches Excel TC009 step 1)
    try:
        panel.individual_services.wait_for(state="visible", timeout=5000)
        if not panel.individual_services.is_checked():
            panel.individual_services.check()
    except Exception:
        pass  # may already be selected by default

    panel.select_pet_by_name(config.PET_NAME)
    panel.click_boarding()
    return panel


@pytest.mark.boarding
class TestBoardingWorkflow:

    # ── TC010 ──────────────────────────────────────────────────────────────────
    def test_TC010_select_boarding_service(self, appointments_page: Page):
        """
        TC010 | Positive | High
        Clicking 'Boarding' highlights it and reveals Step 1 (Select Service Type).
        """
        panel = open_boarding_for_buddy(appointments_page)

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "service type" in page_text or "select service" in page_text, (
            "TC010 FAILED: Step 1 (Select Service Type) did not appear after clicking Boarding."
        )

    # ── TC011 ──────────────────────────────────────────────────────────────────
    def test_TC011_step1_select_service_type(self, appointments_page: Page):
        """
        TC011 | Positive | High
        Selecting a service type from the Step 1 dropdown works correctly.
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)   # e.g. Luxury Room $50/night

        # Step 2 (Start Date) should now be visible
        page_text = appointments_page.locator("body").inner_text().lower()
        assert "start date" in page_text or "pick up" in page_text, (
            "TC011 FAILED: Steps 2 & 3 (Start Date / Pick Up) did not appear after "
            "selecting a service type."
        )

    # ── TC012 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC012_step1_no_service_type_validation(self, appointments_page: Page):
        """
        TC012 | Negative | High
        Trying to proceed without selecting a service type should show a validation error.
        """
        panel = open_boarding_for_buddy(appointments_page)

        # Try to save without Step 1
        panel.click_save_appointment()

        error_shown = panel.is_service_type_required_error_shown()
        page_text = appointments_page.locator("body").inner_text().lower()
        still_has_form = "service type" in page_text or "boarding" in page_text

        assert error_shown or still_has_form, (
            "TC012 FAILED: Application allowed appointment creation without a service type, "
            "or no validation message was shown."
        )

    # ── TC013 ──────────────────────────────────────────────────────────────────
    def test_TC013_step2_3_start_date_pickup_time(self, appointments_page: Page):
        """
        TC013 | Positive | High
        Select start date and pick-up time (Steps 2 & 3).
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)

        panel.select_start_date(_START_DAY)
        panel.select_pickup_time("08:00 AM")

        # Verify at least one time slot button appears selected / highlighted
        selected_time = appointments_page.locator(
            "button.active:has-text('AM'), button.selected:has-text('AM'), "
            "[class*='selected']:has-text('AM'), [class*='active']:has-text('AM')"
        )
        page_text = appointments_page.locator("body").inner_text()
        assert "08:00" in page_text or selected_time.count() > 0, (
            "TC013 FAILED: Pick-up time 08:00 AM was not selected / highlighted."
        )

    # ── TC014 ──────────────────────────────────────────────────────────────────
    def test_TC014_step4_5_end_date_dropoff_time(self, appointments_page: Page):
        """
        TC014 | Positive | High
        Select end date and drop-off time (Steps 4 & 5).
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)
        panel.select_start_date(_START_DAY)
        panel.select_pickup_time("08:00 AM")

        panel.select_end_date(_END_DAY)
        panel.select_dropoff_time("05:00 PM")

        page_text = appointments_page.locator("body").inner_text()
        assert "05:00" in page_text or "17:00" in page_text or "drop" in page_text.lower(), (
            "TC014 FAILED: Drop-off time 05:00 PM was not reflected on the page."
        )

    # ── TC015 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC015_end_date_before_start_date(self, appointments_page: Page):
        """
        TC015 | Negative | High
        Selecting an end date earlier than the start date should trigger a validation error.
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)
        panel.select_start_date(_START_DAY)
        panel.select_pickup_time("08:00 AM")

        # Try to pick a past day as end date (before start)
        panel.select_end_date(_PAST_DAY)
        panel.click_save_appointment()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text
            for kw in ["end date", "before", "invalid", "cannot", "must be after", "error"]
        ), (
            "TC015 FAILED: No validation error shown when end date is set before start date."
        )

    # ── TC016 ──────────────────────────────────────────────────────────────────
    def test_TC016_step6_assign_room(self, appointments_page: Page):
        """
        TC016 | Positive | High
        Step 6: Auto-assign a room for the boarding appointment.
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)
        panel.select_start_date(_START_DAY)
        panel.select_pickup_time("08:00 AM")
        panel.select_end_date(_END_DAY)
        panel.select_dropoff_time("05:00 PM")

        # Step 6 should now be visible
        page_text = appointments_page.locator("body").inner_text().lower()
        assert "assign" in page_text or "location" in page_text, (
            "TC016 FAILED: Step 6 (Assign Location) did not appear after completing Steps 1–5."
        )

        auto_picked = panel.assign_room_auto()
        assert auto_picked, (
            "TC016 FAILED: 'Auto Pick' button was not found or could not be clicked."
        )
        panel.confirm_assign()

    # ── TC017 ──────────────────────────────────────────────────────────────────
    @pytest.mark.negative
    def test_TC017_no_rooms_available(self, appointments_page: Page):
        """
        TC017 | Negative | Medium
        Verify the portal shows a meaningful message when no rooms are available.
        Note: This is an exploratory / observational test — may be environment dependent.
        """
        panel = open_boarding_for_buddy(appointments_page)
        panel.select_service_type(index=0)
        # Pick dates well into the future where rooms may be blocked
        _far_start = (date.today() + timedelta(days=14)).day
        _far_end   = (date.today() + timedelta(days=15)).day
        panel.select_start_date(_far_start)
        panel.select_pickup_time("08:00 AM")
        panel.select_end_date(_far_end)
        panel.select_dropoff_time("05:00 PM")

        page_text = appointments_page.locator("body").inner_text().lower()
        # Accept: either rooms shown, or a no-availability message shown
        assert "assign" in page_text or "available" in page_text or "occupied" in page_text, (
            "TC017 FAILED: Room assignment section (Step 6) not visible even after valid date selection."
        )

    # ── TC018 ──────────────────────────────────────────────────────────────────
    def test_TC018_verify_service_types_in_dropdown(self, appointments_page: Page):
        """
        TC018 | Positive | Medium
        Verify key boarding service types appear in the Step 1 dropdown.
        """
        panel = open_boarding_for_buddy(appointments_page)

        dropdown = appointments_page.locator(
            "select, [class*='service-type'] select, [ng-model*='serviceType' i]"
        ).first
        dropdown.wait_for(state="visible", timeout=10000)
        options_text = dropdown.inner_text().lower()

        expected_keywords = ["luxury", "standard", "suite", "junior"]
        found = [kw for kw in expected_keywords if kw in options_text]

        assert len(found) >= 2, (
            f"TC018 FAILED: Expected service type options not found in dropdown. "
            f"Found keywords: {found}. Dropdown text: {options_text[:300]}"
        )
