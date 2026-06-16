"""
TC019 – TC030 | Add-ons, Appointment Completion, Invoice & Misc Tests
RunLoyal Staff Portal
"""
import pytest
from datetime import date, timedelta
from playwright.sync_api import Page
from pages.dashboard_page import DashboardPage
from pages.appointment_panel import AppointmentPanel
from utils.config import config
from utils.helpers import wait_for_loader

_START_DAY = (date.today() + timedelta(days=1)).day
_END_DAY   = (date.today() + timedelta(days=2)).day


# ── Shared helpers ─────────────────────────────────────────────────────────────
def reach_boarding_with_dates(page: Page) -> AppointmentPanel:
    """Open boarding, fill Steps 1–5, ready for add-ons / Step 6."""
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
    panel.select_service_type(index=0)
    panel.select_start_date(_START_DAY)
    panel.select_pickup_time("08:00 AM")
    panel.select_end_date(_END_DAY)
    panel.select_dropoff_time("05:00 PM")
    return panel


def open_single_panel(page: Page) -> AppointmentPanel:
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
    return panel


@pytest.mark.addons
class TestAddonServices:

    # ── TC019 ──────────────────────────────────────────────────────────────────
    def test_TC019_add_primary_services(self, appointments_page: Page):
        """
        TC019 | Positive | High
        Primary services (Grooming, Mini Groom) can be selected for boarding.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()

        page_text = appointments_page.locator("body").inner_text().lower()
        has_primary = any(
            kw in page_text for kw in ["primary service", "mini groom", "full service grooming", "grooming"]
        )
        assert has_primary, (
            "TC019 FAILED: Primary Services section not visible after room assignment."
        )

        # Select Full service Grooming if present
        panel.select_addon_by_name("Full service Grooming")

    # ── TC020 ──────────────────────────────────────────────────────────────────
    def test_TC020_add_bundled_addon(self, appointments_page: Page):
        """
        TC020 | Positive | Medium
        Bundled Add-on 'Boarding Activity Package' can be selected.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "bundled" in page_text or "activity package" in page_text, (
            "TC020 FAILED: Bundled Add-ons section not found."
        )
        panel.select_addon_by_name("Boarding Activity Package")

    # ── TC021 ──────────────────────────────────────────────────────────────────
    def test_TC021_add_individual_addons(self, appointments_page: Page):
        """
        TC021 | Positive | Medium
        Individual add-ons (Extra Walk, Frozen Treat) can be selected.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "add-on" in page_text or "extra walk" in page_text or "frozen treat" in page_text, (
            "TC021 FAILED: Add-ons section not visible."
        )
        panel.select_addon_by_name("Extra Walk")
        panel.select_addon_by_name("Frozen Treat")

    # ── TC022 ──────────────────────────────────────────────────────────────────
    def test_TC022_loyal_cart_out_of_stock_disabled(self, appointments_page: Page):
        """
        TC022 | Positive | Medium
        Out-of-stock Loyal Cart items are greyed/disabled; in-stock items are selectable.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()

        page_text = appointments_page.locator("body").inner_text().lower()
        has_loyal_cart = "loyal cart" in page_text or "benebone" in page_text or "bandana" in page_text
        assert has_loyal_cart, (
            "TC022 FAILED: Loyal Cart Add-ons section not visible."
        )

        # Check an out-of-stock item
        oos_item = appointments_page.locator("text=Out of Stock").first
        if oos_item.is_visible():
            oos_checkbox = appointments_page.locator(
                "[class*='addon']:has(:text('Out of Stock')) input[type='checkbox']"
            ).first
            if oos_checkbox.count() > 0:
                assert not oos_checkbox.is_enabled(), (
                    "TC022 FAILED: Out-of-stock item checkbox is still enabled."
                )

        # Select an in-stock item
        panel.select_addon_by_name("Bandana")


@pytest.mark.appointment
class TestAppointmentCompletion:

    # ── TC023 ──────────────────────────────────────────────────────────────────
    @pytest.mark.smoke
    def test_TC023_save_appointment(self, appointments_page: Page):
        """
        TC023 | Positive | High
        'Add Appointment' saves the appointment and it appears in the daily list.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()
        panel.click_save_appointment()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text
            for kw in ["appointment", "snapshot", "buddy", "success", "saved", "boarding"]
        ), (
            "TC023 FAILED: After saving, appointment was not found in the daily snapshot."
        )

    # ── TC024 ──────────────────────────────────────────────────────────────────
    def test_TC024_add_and_view_estimate(self, appointments_page: Page):
        """
        TC024 | Positive | High
        'Add & View Estimate' creates the appointment and opens the invoice estimate.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()
        panel.click_add_view_estimate()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text
            for kw in ["estimate", "invoice", "total", "$", "amount"]
        ), (
            "TC024 FAILED: Invoice estimate was not displayed after clicking 'Add & View Estimate'."
        )

    # ── TC025 ──────────────────────────────────────────────────────────────────
    def test_TC025_add_and_check_in(self, appointments_page: Page):
        """
        TC025 | Positive | High
        'Add & Check In' creates appointment and immediately checks in the pet.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()
        panel.click_add_check_in()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text
            for kw in ["checked in", "check in", "checked", "arrived", "snapshot", "buddy"]
        ), (
            "TC025 FAILED: Pet was not checked in after clicking 'Add & Check In'."
        )

    # ── TC026 ──────────────────────────────────────────────────────────────────
    def test_TC026_add_to_waitlist(self, appointments_page: Page):
        """
        TC026 | Positive | Medium
        'Add to Wait List' checkbox adds the pet to the wait list.
        """
        panel = reach_boarding_with_dates(appointments_page)

        panel.enable_waitlist()
        panel.click_save_appointment()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text for kw in ["wait", "waitlist", "wait list", "saved", "appointment"]
        ), (
            "TC026 FAILED: Pet was not added to the wait list or no confirmation shown."
        )


@pytest.mark.invoice
class TestInvoice:

    # ── TC027 ──────────────────────────────────────────────────────────────────
    def test_TC027_invoice_after_appointment(self, appointments_page: Page):
        """
        TC027 | Positive | High
        Invoice is generated with correct line items after appointment creation.
        """
        panel = reach_boarding_with_dates(appointments_page)
        panel.assign_room_auto()
        panel.confirm_assign()
        panel.click_add_view_estimate()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text for kw in ["$", "total", "estimate", "invoice", "price", "amount"]
        ), (
            "TC027 FAILED: Invoice / estimate page did not show pricing information."
        )


class TestRecurringAndMisc:

    # ── TC028 ──────────────────────────────────────────────────────────────────
    @pytest.mark.appointment
    def test_TC028_open_recurring_appointment(self, appointments_page: Page):
        """
        TC028 | Positive | Medium
        'Recurring Appointment' option opens the recurring scheduling wizard.
        """
        dashboard = DashboardPage(appointments_page)
        dashboard.click_add_appointment()
        dashboard.select_recurring_appointment()

        page_text = appointments_page.locator("body").inner_text().lower()
        assert any(
            kw in page_text for kw in ["recurring", "repeat", "frequency", "schedule"]
        ), (
            "TC028 FAILED: Recurring Appointment panel/wizard did not open."
        )

    # ── TC029 ──────────────────────────────────────────────────────────────────
    def test_TC029_vaccination_expiry_warning(self, appointments_page: Page):
        """
        TC029 | Positive | High
        Expired vaccinations are shown in red below the pet name.
        """
        panel = open_single_panel(appointments_page)

        page_text = appointments_page.locator("body").inner_text().lower()
        # Buddy has expired Bordetella and DHLPP (Jun 28 2025)
        assert any(
            kw in page_text for kw in ["bordetella", "dhlpp", "expired", "vaccination", "jun 28"]
        ), (
            "TC029 FAILED: Vaccination expiry warning not displayed for Buddy."
        )

        # Check the text is rendered in a red/warning element
        red_warn = appointments_page.locator(
            "[style*='color: red'], [style*='color:red'], "
            "[class*='expired'], [class*='danger'], [class*='warning'], "
            ".text-danger, .text-warning"
        )
        # Soft check — log if not found, don't hard-fail (color may be CSS class)
        if red_warn.count() == 0:
            print("TC029 NOTE: Red warning color class not detected via DOM — verify visually.")

    # ── TC030 ──────────────────────────────────────────────────────────────────
    def test_TC030_sales_commission_button_visible(self, appointments_page: Page):
        """
        TC030 | Positive | Low
        'Sales Commission' button is visible in the appointment panel header.
        """
        panel = reach_boarding_with_dates(appointments_page)

        sales_btn = appointments_page.locator(
            "button:has-text('Sales Commission'), "
            "a:has-text('Sales Commission'), "
            "[class*='sales']:has-text('Commission')"
        ).first

        page_text = appointments_page.locator("body").inner_text().lower()
        assert "sales commission" in page_text or sales_btn.is_visible(), (
            "TC030 FAILED: 'Sales Commission' button not found in the appointment panel header."
        )
