import time
from playwright.sync_api import Page
from utils.helpers import wait_for_loader


class AppointmentPanel:

    def __init__(self, page: Page):
        self.page = page

        # Search
        self.search_input = page.locator(
            "input[placeholder*='search' i], input[placeholder*='pet' i], "
            "input[placeholder*='owner' i], input[ng-model*='search' i]"
        ).first

        # Search results table rows
        self.search_results = page.locator("table tbody tr, .search-results tr, [class*='search-result'] tr")

        # Service type radios
        self.individual_services   = page.locator("input[value*='individual' i], label:has-text('Individual Services') input, label:has-text('Individual') input").first
        self.bundled_services      = page.locator("label:has-text('Bundled Services') input").first
        self.bundled_experiences   = page.locator("label:has-text('Bundled Experiences') input").first

        # Pet list checkboxes  (dynamic — use search by name)
        # Service options on right panel
        self.boarding_option    = page.locator("button:has-text('Boarding'), [ng-click*='boarding' i], [class*='service-option']:has-text('Boarding'), [class*='service-item']:has-text('Boarding')").first
        self.daycare_option     = page.locator("div:has-text('Daycare'), button:has-text('Daycare')").first
        self.meet_greet_option  = page.locator("div:has-text('Meet And Greet'), div:has-text('Meet & Greet')").first

        # Action buttons (top right of panel)
        self.btn_add_appointment   = page.locator("button:has-text('Add Appointment')").first
        self.btn_add_view_estimate = page.locator("button:has-text('Add & View Estimate')").first
        self.btn_add_check_in      = page.locator("button:has-text('Add & Check In')").first
        self.chk_waitlist          = page.locator("input[type='checkbox'][ng-model*='wait' i], label:has-text('Wait List') input").first

        # Step 1 – Service type dropdown
        self.service_type_dropdown = page.locator("select[ng-model*='service' i], [class*='step-1'] select, label:has-text('Service Type') + * select").first

        # Steps 2–5 – Date / time pickers
        # Calendars rendered as tables; pick cells by text
        self.step2_calendar = page.locator("[class*='step-2'] table, [id*='step2'] table").first
        self.step4_calendar = page.locator("[class*='step-4'] table, [id*='step4'] table").first

        # Step 6 – Room assignment
        self.btn_auto_pick = page.locator("button:has-text('Auto Pick')").first
        self.btn_assign    = page.locator("button:has-text('Assign'):not(:has-text('Auto'))").first

    # ── Search ────────────────────────────────────────────────────────────────

    def search_owner(self, name: str):
        self.search_input.wait_for(state="visible", timeout=12000)
        self.search_input.fill(name)
        time.sleep(1.5)   # debounce

    def get_search_result_count(self) -> int:
        try:
            self.search_results.first.wait_for(state="visible", timeout=8000)
            return self.search_results.count()
        except Exception:
            return 0

    def select_owner_by_index(self, index: int = 0):
        self.search_results.nth(index).click()
        wait_for_loader(self.page)

    def select_owner_by_name(self, owner_name: str):
        row = self.page.locator(f"table tbody tr:has-text('{owner_name}')").first
        row.wait_for(state="visible", timeout=8000)
        row.click()
        wait_for_loader(self.page)

    # ── Pet selection ─────────────────────────────────────────────────────────

    def select_pet_by_name(self, pet_name: str):
        checkbox = self.page.locator(
            f"label:has-text('{pet_name}') input[type='checkbox'], "
            f"tr:has-text('{pet_name}') input[type='checkbox']"
        ).first
        checkbox.wait_for(state="visible", timeout=8000)
        if not checkbox.is_checked():
            checkbox.check()
        wait_for_loader(self.page)

    def get_visible_pet_names(self) -> list[str]:
        pets = self.page.locator("label:has-text('Dog'), [class*='pet-name'], td:has-text('Dog')")
        return [pets.nth(i).inner_text().strip() for i in range(pets.count())]

    def get_visible_services(self) -> list[str]:
        services = self.page.locator("[class*='service-item'], .service-list div, [ng-repeat*='service']")
        return [services.nth(i).inner_text().strip() for i in range(min(services.count(), 10))]

    # ── Service selection ─────────────────────────────────────────────────────

    def click_boarding(self):
        self.boarding_option.wait_for(state="visible", timeout=10000)
        self.boarding_option.click()
        wait_for_loader(self.page)

    def select_service_type(self, index: int = 0):
        """Select the nth option in the Step 1 service type dropdown."""
        dropdown = self.page.locator(
            "[class*='service-type'] select, [ng-model*='serviceType' i], select[ng-model*='service' i]"
        ).first
        dropdown.wait_for(state="visible", timeout=10000)
        options = dropdown.locator("option")
        options_count = options.count()
        # Skip blank first option
        target = min(index + 1, options_count - 1)
        dropdown.select_option(index=target)
        wait_for_loader(self.page)

    def is_service_type_required_error_shown(self) -> bool:
        from utils.helpers import assert_toast_or_text
        return assert_toast_or_text(self.page, "service type", "required", "select service")

    # ── Date / Time pickers ───────────────────────────────────────────────────

    def _pick_calendar_day(self, step_label: str, day: int):
        """Click a day number in a calendar associated with the given step label."""
        cal = self.page.locator(
            f"[class*='step']:has-text('{step_label}') td:has-text('{day}'), "
            f"table td:has-text('{day}')"
        )
        # Filter to exact day cells (avoid e.g. day 1 matching 10, 11…)
        for i in range(cal.count()):
            cell = cal.nth(i)
            if cell.inner_text().strip() == str(day):
                cell.click()
                time.sleep(0.5)
                return
        # Fallback — click first match
        cal.first.click()
        time.sleep(0.5)

    def select_start_date(self, day: int):
        self._pick_calendar_day("Start Date", day)

    def select_end_date(self, day: int):
        self._pick_calendar_day("End Date", day)

    def _pick_time_slot(self, label_contains: str, time_text: str):
        """Click a time slot button."""
        slot = self.page.locator(
            f"button:has-text('{time_text}'), "
            f"[class*='time']:has-text('{time_text}')"
        ).first
        slot.wait_for(state="visible", timeout=8000)
        slot.click()
        time.sleep(0.3)

    def select_pickup_time(self, time_text: str = "08:00 AM"):
        self._pick_time_slot("Pick Up", time_text)

    def select_dropoff_time(self, time_text: str = "05:00 PM"):
        self._pick_time_slot("Drop Off", time_text)

    # ── Room assignment ────────────────────────────────────────────────────────

    def assign_room_auto(self) -> bool:
        try:
            self.btn_auto_pick.wait_for(state="visible", timeout=10000)
            self.btn_auto_pick.click()
            wait_for_loader(self.page)
            return True
        except Exception:
            return False

    def confirm_assign(self):
        try:
            self.btn_assign.wait_for(state="visible", timeout=8000)
            self.btn_assign.click()
            wait_for_loader(self.page)
        except Exception:
            pass

    # ── Add-ons ────────────────────────────────────────────────────────────────

    def select_addon_by_name(self, addon_name: str):
        chk = self.page.locator(
            f"label:has-text('{addon_name}') input[type='checkbox'], "
            f"[class*='addon']:has-text('{addon_name}') input"
        ).first
        if chk.is_visible() and not chk.is_checked():
            chk.check()

    def is_addon_out_of_stock(self, addon_name: str) -> bool:
        item = self.page.locator(f"[class*='addon']:has-text('{addon_name}'), label:has-text('{addon_name}')").first
        try:
            return "out of stock" in item.inner_text().lower()
        except Exception:
            return False

    # ── Final actions ──────────────────────────────────────────────────────────

    def click_save_appointment(self):
        self.btn_add_appointment.wait_for(state="visible", timeout=8000)
        self.btn_add_appointment.click()
        wait_for_loader(self.page)

    def click_add_view_estimate(self):
        self.btn_add_view_estimate.wait_for(state="visible", timeout=8000)
        self.btn_add_view_estimate.click()
        wait_for_loader(self.page)

    def click_add_check_in(self):
        self.btn_add_check_in.wait_for(state="visible", timeout=8000)
        self.btn_add_check_in.click()
        wait_for_loader(self.page)

    def enable_waitlist(self):
        try:
            self.chk_waitlist.check()
        except Exception:
            wl = self.page.locator("label:has-text('Wait List'), text=Wait List").first
            wl.click()
