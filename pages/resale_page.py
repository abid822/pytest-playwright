import re

from playwright.sync_api import Page, expect

from locators.resale_locators import ResaleLocators
from pages.base_page import BasePage

# Showcase rows that stay on the Resale page. Promo tiles rotate.
CORE_SECTIONS = [
    "Shop open box electronics",
    "Shop open box home and kitchen",
    "Last chance open box deals",
]


class ResalePage(BasePage):
    """Amazon Resale: open-box sections, then a priced product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _section_heading(self, name: str):
        # Title text includes surrounding whitespace. Match the showcase label.
        return self.page.locator(ResaleLocators.SECTION_TITLE).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def _resale_ready(self) -> bool:
        # The document title says Amazon Resale, and a showcase has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Amazon Resale", title, re.I):
                return False
            heading = self._section_heading(CORE_SECTIONS[0])
            return heading.count() > 0 and heading.is_visible()
        except Exception:
            return False

    def open_resale(self) -> None:
        # Step 1: Open Amazon Resale.
        # The first response is sometimes a shell with no showcase rows.
        self.open(ResaleLocators.URL)
        for _ in range(2):
            if self._resale_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Amazon Resale is showing, not a bot checkpoint.
        expect(self.page).to_have_url(re.compile(r"node=10158976011(?:&|$)"))
        self.expect_title(re.compile(r"Amazon Resale", re.I))
        expect(self._section_heading(CORE_SECTIONS[0])).to_be_visible()

    def expect_core_sections(self, names: list[str] | None = None) -> None:
        # Step 1: Each core open-box section is listed
        missing = []
        for name in names or CORE_SECTIONS:
            heading = self._section_heading(name)
            try:
                heading.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Amazon Resale sections: {missing}"

    def expect_electronics_section(self) -> None:
        # Electronics stays in the showcase row. The label is the section name.
        heading = self._section_heading("Shop open box electronics")
        heading.scroll_into_view_if_needed()
        expect(heading).to_be_visible()

    def expect_warehouse_deals_note(self) -> None:
        # The FAQ still names the old Warehouse Deals store.
        note = self.page.get_by_text(re.compile(r"previously Warehouse Deals", re.I))
        note.first.scroll_into_view_if_needed()
        expect(note.first).to_be_visible()

    def expect_priced_product(self) -> None:
        # An open-box product card shows a dollar price.
        price = self.page.locator(ResaleLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Resale product has no price: {text!r}"
        )
