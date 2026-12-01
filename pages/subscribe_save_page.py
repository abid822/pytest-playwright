import re

from playwright.sync_api import Page, expect

from locators.subscribe_save_locators import SubscribeSaveLocators
from pages.base_page import BasePage

# Categories that stay in the Shop by Category row. Seasonal tiles rotate.
CORE_CATEGORIES = [
    "Household",
    "Baby Care",
    "Pet Supplies",
    "Grocery",
]


class SubscribeSavePage(BasePage):
    """Amazon Subscribe & Save: store categories, then a priced Grocery product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _store_heading(self):
        return self.page.get_by_role(
            "heading", name=re.compile(r"^\s*Shop by Category\s*$", re.I)
        )

    def _category_link(self, name: str):
        return self.page.locator(
            SubscribeSaveLocators.CATEGORY_LINK.format(name)
        ).first

    def _store_ready(self) -> bool:
        # The store heading says Shop by Category, and a category tile has painted.
        try:
            heading = self._store_heading()
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self._category_link(CORE_CATEGORIES[0]).count() > 0
        except Exception:
            return False

    def open_subscribe_save(self) -> None:
        # Step 1: Open the Subscribe & Save store.
        # The first response is sometimes a shell with no category tiles.
        self.open(SubscribeSaveLocators.URL)
        for _ in range(2):
            if self._store_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: The Subscribe & Save store is showing, not a bot checkpoint.
        # The page heading says "Shop by Category".
        expect(self.page).to_have_url(re.compile(r"node=5856181011(?:&|$)"))
        self.expect_title(re.compile(r"Subscribe\s*&\s*Save", re.I))
        expect(self._store_heading().first).to_be_visible()

    def expect_core_categories(self, names: list[str] | None = None) -> None:
        # Step 1: The Shop by Category heading is on screen
        expect(self._store_heading().first).to_be_visible()
        # Step 2: Each core category tile is listed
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
        assert not missing, f"Missing Subscribe & Save categories: {missing}"

    def _category_ready(self) -> bool:
        try:
            if not re.search(r"5856181011", self.page.url or ""):
                return False
            return self.page.locator(SubscribeSaveLocators.PRODUCT_PRICE).count() > 0
        except Exception:
            return False

    def open_category(self, name: str) -> None:
        # Step 1: Open that category from the Shop by Category row
        link = self._category_link(name)
        link.scroll_into_view_if_needed()
        expect(link).to_be_visible()
        href = link.get_attribute("href") or ""
        assert "5856181011" in href, f"{name} category link is not in Subscribe & Save"
        link.click()
        # Step 2: If the click does not leave the landing page, follow the href
        self.expect_url_or_follow(re.compile(r"5856181011"), href)
        # The click sometimes lands on a shell: right URL, empty grid.
        # A reload paints the results. A second goto of the same href does not.
        if not self._category_ready():
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(r"5856181011"))

    def expect_priced_product(self) -> None:
        # A product card on the category page shows a dollar price.
        price = self.page.locator(SubscribeSaveLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Subscribe & Save product has no price: {text!r}"
        )
