import re

from playwright.sync_api import Page, expect

from locators.luxury_locators import LuxuryLocators
from pages.base_page import BasePage

# Departments that stay in the Luxury Stores subnav. Seasonal tiles rotate.
CORE_CATEGORIES = [
    "Women",
    "Men",
    "Beauty",
    "Home",
]


class LuxuryPage(BasePage):
    """Amazon Luxury Stores: store categories, then a priced product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _category_link(self, name: str):
        # Link text includes surrounding whitespace. Match the subnav label.
        return self.page.locator(LuxuryLocators.CATEGORY_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def _store_ready(self) -> bool:
        # The document title says Luxury, and a department link has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Luxury", title, re.I):
                return False
            link = self._category_link(CORE_CATEGORIES[0])
            return link.count() > 0 and link.is_visible()
        except Exception:
            return False

    def open_luxury(self) -> None:
        # Step 1: Open Luxury Stores.
        # The first response is sometimes a shell with no department subnav.
        self.open(LuxuryLocators.URL)
        for _ in range(2):
            if self._store_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Luxury Stores is showing, not a bot checkpoint.
        # /luxurystores redirects to the Luxury homepage browse node.
        expect(self.page).to_have_url(
            re.compile(r"amazon\.com/(?:luxurystores(?:[/?#]|$)|b\?node=\d+)", re.I)
        )
        self.expect_title(re.compile(r"Luxury", re.I))
        expect(self._category_link(CORE_CATEGORIES[0])).to_be_visible()

    def expect_core_categories(self, names: list[str] | None = None) -> None:
        # Step 1: The store subnav is on screen
        expect(self._category_link(CORE_CATEGORIES[0])).to_be_visible()
        # Step 2: Each core department is listed
        missing = []
        for name in names or CORE_CATEGORIES:
            link = self._category_link(name)
            try:
                link.scroll_into_view_if_needed(timeout=3000)
                visible = link.count() > 0 and link.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Luxury Stores departments: {missing}"

    def expect_women_category(self) -> None:
        # Women stays in the subnav. The label is the link name.
        link = self._category_link("Women")
        expect(link).to_be_visible()

    def expect_priced_product(self) -> None:
        # A product card on the Luxury Stores page shows a dollar price.
        price = self.page.locator(LuxuryLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Luxury product has no price: {text!r}"
        )
