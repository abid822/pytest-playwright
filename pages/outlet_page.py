import re

from playwright.sync_api import Page, expect

from locators.outlet_locators import OutletLocators
from pages.base_page import BasePage

# Departments that stay in the Outlet strip. Seasonal tiles rotate.
CORE_CATEGORIES = [
    "Fashion",
    "Home",
    "Kitchen",
    "Electronics",
]


class OutletPage(BasePage):
    """Amazon Outlet: store departments, then a priced Kitchen product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _store_heading(self):
        return self.page.get_by_role(
            "heading", name=re.compile(r"^\s*Shop Amazon Outlet\s*$", re.I)
        )

    def _outlet_ready(self) -> bool:
        # The store heading says Shop Amazon Outlet, and a department tile has painted.
        try:
            heading = self._store_heading()
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self.page.locator(OutletLocators.CATEGORY_LINK).count() > 0
        except Exception:
            return False

    def open_outlet(self) -> None:
        # Step 1: Open the Amazon Outlet store.
        # The first response is sometimes a shell with no department tiles.
        self.open(OutletLocators.URL)
        for _ in range(2):
            if self._outlet_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: The Outlet store is showing, not a bot checkpoint.
        # The page heading says "Shop Amazon Outlet".
        expect(self.page).to_have_url(re.compile(r"amazon\.com/outlet(?:[/?#]|$)"))
        expect(self._store_heading().first).to_be_visible()

    def _category_link(self, name: str):
        # Tile text includes surrounding whitespace. Match the department label.
        return self.page.locator(OutletLocators.CATEGORY_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def expect_core_categories(self, names: list[str] | None = None) -> None:
        # Step 1: The Outlet heading is on screen
        expect(self._store_heading().first).to_be_visible()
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
        assert not missing, f"Missing Amazon Outlet departments: {missing}"

    def _category_heading(self, name: str):
        return self.page.get_by_role(
            "heading", name=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )

    def _category_ready(self, name: str) -> bool:
        try:
            heading = self._category_heading(name)
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self.page.locator(OutletLocators.PRODUCT_PRICE).count() > 0
        except Exception:
            return False

    def open_category(self, name: str) -> None:
        # Step 1: Open that department from the Outlet strip
        link = self._category_link(name)
        link.scroll_into_view_if_needed()
        expect(link).to_be_visible()
        href = link.get_attribute("href") or ""
        match = re.search(r"node=(\d+)", href)
        assert match, f"{name} department link has no node"
        node = match.group(1)
        link.click()
        # Step 2: If the click does not leave the landing page, follow the href
        self.expect_url_or_follow(re.compile(rf"node={node}(?:&|$)"), href)
        # The click sometimes lands on a shell: right URL, empty grid.
        # A reload paints the department. A second goto of the same href does not.
        if not self._category_ready(name):
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(rf"node={node}(?:&|$)"))
        expect(self._store_heading().first).to_be_visible()
        expect(self._category_heading(name).first).to_be_visible()

    def expect_priced_product(self) -> None:
        # A product card on the department page shows a dollar price.
        price = self.page.locator(OutletLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Outlet product has no price: {text!r}"
        )
