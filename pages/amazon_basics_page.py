import re

from playwright.sync_api import Page, expect

from locators.amazon_basics_locators import AmazonBasicsLocators
from pages.base_page import BasePage

STORE_URL = re.compile(
    r"amazon[_-]?basics|/stores/AmazonBasics",
    re.I,
)
STORE_TITLE = re.compile(r"Amazon\s*Basics", re.I)


class AmazonBasicsPage(BasePage):
    """Amazon Basics: the brand store page loads."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.brand_logo = page.locator(AmazonBasicsLocators.BRAND_LOGO)
        self.store_nav = page.locator(AmazonBasicsLocators.STORE_NAV)
        self.category_link = page.locator(AmazonBasicsLocators.CATEGORY_LINK)
        self.product_tile = page.locator(AmazonBasicsLocators.PRODUCT_TILE)

    def _brand_mark(self):
        # Logo, a store heading, or the brand name in the store header.
        # Product tiles also say Amazon Basics; those are not the brand mark.
        exact = re.compile(r"^Amazon\s*Basics$", re.I)
        heading = self.page.get_by_role("heading", name=exact)
        brand_link = self.page.locator(
            AmazonBasicsLocators.STORE_NAV
        ).get_by_role("link", name=exact)
        logo = self.brand_logo
        return logo.or_(heading).or_(brand_link)

    def _on_store_url(self) -> bool:
        return STORE_URL.search(self.page.url or "") is not None

    def _has_store_title(self) -> bool:
        return STORE_TITLE.search(self.page.title() or "") is not None

    def _nav_or_tile_visible(self) -> bool:
        try:
            nav = self.store_nav.locator("visible=true")
            if nav.count() > 0 and nav.first.is_visible():
                return True
            category = self.category_link.locator("visible=true")
            if category.count() > 0 and category.first.is_visible():
                return True
            tile = self.product_tile.locator("visible=true")
            return tile.count() > 0 and tile.first.is_visible()
        except Exception:
            return False

    def _store_ready(self) -> bool:
        # The first response can be a 429 dog page or a shell with no brand mark.
        try:
            if not self._on_store_url() or not self._has_store_title():
                return False
            mark = self._brand_mark().locator("visible=true")
            if mark.count() == 0 or not mark.first.is_visible():
                return False
            return self._nav_or_tile_visible()
        except Exception:
            return False

    def _retry_store(self) -> None:
        # A 429 or dog page needs another goto. A blank store URL needs a reload.
        title = (self.page.title() or "").strip()
        if self._error_page_shown() or re.search(r"page not found", title, re.I):
            self.page.goto(
                AmazonBasicsLocators.URL, wait_until="domcontentloaded"
            )
        elif self._on_store_url() and not title:
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(
                AmazonBasicsLocators.URL, wait_until="domcontentloaded"
            )
        self.wait_for_page_load()
        # Click through continue-shopping without skipping yet, so a retry can run.
        self.click_continue_shopping()
        if not self._on_store_url() and not self._error_page_shown():
            self.page.goto(
                AmazonBasicsLocators.URL, wait_until="domcontentloaded"
            )
            self.wait_for_page_load()
            self.click_continue_shopping()

    def open_amazon_basics(self) -> None:
        # Step 1: Open the Amazon Basics brand store.
        # /amazonbasics redirects to /Amazon_Basics. The first response is
        # sometimes a 429 dog page or a shell with no logo.
        self.page.goto(AmazonBasicsLocators.URL, wait_until="domcontentloaded")
        self.wait_for_page_load()
        expect(self.page).to_have_url(re.compile(r"amazon\.com", re.I))
        self.click_continue_shopping()
        for _ in range(4):
            if self._store_ready():
                break
            self._retry_store()
        # Step 2: Amazon Basics is showing, not a bot checkpoint.
        self.dismiss_continue_shopping()
        self.expect_amazon_basics_store()

    def expect_amazon_basics_store(self) -> None:
        # The store URL keeps amazonbasics / Amazon_Basics, or a stores path.
        expect(self.page).to_have_url(STORE_URL)
        title = self.page.title() or ""
        if title.strip():
            assert STORE_TITLE.search(title), f"Unexpected title: {title!r}"
        else:
            self.expect_title(STORE_TITLE)
        expect(self._brand_mark().locator("visible=true").first).to_be_visible()
        nav = self.store_nav.locator("visible=true")
        category = self.category_link.locator("visible=true")
        tile = self.product_tile.locator("visible=true")
        expect(nav.or_(category).or_(tile).locator("visible=true").first).to_be_visible()
