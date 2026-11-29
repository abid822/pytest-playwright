import re

from playwright.sync_api import Page, expect

from locators.health_household_locators import HealthHouseholdLocators
from pages.base_page import BasePage

# Aisles that stay under Browse Aisles. Seasonal deals rotate.
CORE_AISLES = [
    "Cleaning Supplies",
    "Paper & Plastic",
    "Laundry",
    "Dishwashing",
]


class HealthHouseholdPage(BasePage):
    """Health & Household: store aisles, then a priced Laundry product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _store_heading(self):
        return self.page.get_by_role(
            "heading",
            name=re.compile(r"^\s*Household, Health & Baby Care\s*$", re.I),
        )

    def _store_ready(self) -> bool:
        # The store heading says Household, Health & Baby Care, and an aisle card has painted.
        try:
            heading = self._store_heading()
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self.page.locator(HealthHouseholdLocators.AISLE_LINK).count() > 0
        except Exception:
            return False

    def open_health_household(self) -> None:
        # Step 1: Open the Health & Household store.
        # The first response is sometimes a shell with no aisle cards.
        self.open(HealthHouseholdLocators.URL)
        for _ in range(2):
            if self._store_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: The Health & Household store is showing, not a bot checkpoint.
        # The page heading says "Household, Health & Baby Care".
        expect(self.page).to_have_url(re.compile(r"node=3760901(?:&|$)"))
        self.expect_title(re.compile(r"Everyday Essentials|Health", re.I))
        expect(self._store_heading().first).to_be_visible()
        expect(
            self.page.get_by_role(
                "heading", name=re.compile(r"^\s*Browse Aisles\s*$", re.I)
            ).first
        ).to_be_visible()

    def _aisle_link(self, name: str):
        # Link text includes surrounding whitespace. Match the aisle label.
        return self.page.locator(HealthHouseholdLocators.AISLE_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def expect_core_aisles(self, names: list[str] | None = None) -> None:
        # Step 1: The Health & Household heading is on screen
        expect(self._store_heading().first).to_be_visible()
        # Step 2: Each core aisle is listed
        missing = []
        for name in names or CORE_AISLES:
            link = self._aisle_link(name)
            if link.count() == 0:
                missing.append(name)
        assert not missing, f"Missing Health & Household aisles: {missing}"

    def _aisle_heading(self, name: str):
        return self.page.get_by_role(
            "heading", name=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )

    def _aisle_ready(self, name: str) -> bool:
        try:
            heading = self._aisle_heading(name)
            return heading.count() > 0 and heading.first.is_visible()
        except Exception:
            return False

    def open_aisle(self, name: str) -> None:
        # Step 1: Open that aisle from the Browse Aisles cards
        link = self._aisle_link(name)
        expect(link).to_be_visible()
        href = link.get_attribute("href") or ""
        match = re.search(r"node=(\d+)", href)
        assert match, f"{name} aisle link has no node"
        node = match.group(1)
        link.click()
        # Step 2: If the click does not leave the landing page, follow the href
        self.expect_url_or_follow(re.compile(rf"node={node}(?:&|$)"), href)
        # The click sometimes lands on a shell: right URL, empty title.
        # A reload paints the aisle. A second goto of the same href does not.
        if not self._aisle_ready(name):
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(rf"node={node}(?:&|$)"))
        self.expect_title(re.compile(rf"Everyday Essentials|{re.escape(name)}", re.I))
        expect(self._aisle_heading(name).first).to_be_visible()

    def expect_priced_product(self) -> None:
        # A product card on the aisle page shows a dollar price.
        price = self.page.locator(HealthHouseholdLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Health & Household product has no price: {text!r}"
        )
