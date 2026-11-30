import re

from playwright.sync_api import Page, expect

from locators.home_locators import SearchLocators
from locators.location_locators import LocationLocators
from pages.base_page import BasePage

# Countries that stay in the "ship outside the US" list. The rest rotate.
CORE_COUNTRIES = {
    "Canada": "CA",
    "United Kingdom": "GB",
    "Japan": "JP",
    "Mexico": "MX",
}


class LocationPage(BasePage):
    """Header Deliver to chooser: a ZIP code field and ship-outside countries."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header_link = page.locator(LocationLocators.HEADER_LINK)
        self.zip_input = page.locator(LocationLocators.ZIP_INPUT)
        self.apply_button = page.locator(LocationLocators.APPLY)
        self.country_select = page.locator(LocationLocators.COUNTRY_SELECT)

    def _heading(self):
        return self.page.get_by_role(
            "heading", name=re.compile(r"^\s*Choose your location\s*$", re.I)
        )

    def open_location_chooser(self) -> None:
        # Step 1: Open Amazon home and wait for the search box
        self.open()
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        # Step 2: Open Deliver to. The city line changes, the word Deliver does not.
        expect(self.header_link).to_be_visible()
        expect(self.header_link).to_contain_text(re.compile(r"Deliver", re.I))
        self.header_link.click()
        # Step 3: The chooser is showing. A second click opens it if the first missed.
        try:
            expect(self._heading().first).to_be_visible(timeout=8000)
        except AssertionError:
            self.header_link.click()
            expect(self._heading().first).to_be_visible()
        expect(self.zip_input).to_be_visible()

    def expect_zip_and_ship_countries(
        self, names: dict[str, str] | None = None
    ) -> None:
        # The ZIP field is empty, Apply is offered, and the core countries are listed.
        # Do not apply a ZIP. That would change the shared delivery location.
        expect(self._heading().first).to_be_visible()
        expect(self.zip_input).to_be_visible()
        expect(self.zip_input).to_be_enabled()
        expect(self.zip_input).to_have_value("")
        expect(self.zip_input).to_have_accessible_name(re.compile(r"zip code", re.I))
        expect(self.apply_button).to_be_visible()
        expect(self.apply_button).to_contain_text(re.compile(r"^\s*Apply\s*$", re.I))
        sign_in = self.page.get_by_text(
            re.compile(r"Sign in to see your addresses", re.I)
        )
        expect(sign_in.first).to_be_visible()
        select = self.country_select
        expect(select).to_be_attached()
        missing = []
        for name, code in (names or CORE_COUNTRIES).items():
            option = select.locator("option").filter(
                has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
            )
            if option.count() == 0:
                missing.append(name)
                continue
            value = option.first.get_attribute("value") or ""
            if value != code:
                missing.append(f"{name} ({value})")
        assert not missing, f"Missing ship-outside countries: {missing}"
        expect(self.zip_input).to_have_value("")
