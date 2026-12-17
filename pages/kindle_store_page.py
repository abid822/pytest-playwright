import re

from playwright.sync_api import Page, expect

from locators.kindle_store_locators import KindleStoreLocators
from pages.base_page import BasePage


class KindleStorePage(BasePage):
    """Amazon Kindle eBooks: the store page loads."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.subnav = page.locator(KindleStoreLocators.SUBNAV)

    def _kindle_label(self):
        # A heading, the store strip, or the header shortcut. The label says Kindle.
        pattern = re.compile(r"Kindle", re.I)
        heading = self.page.get_by_role("heading", name=pattern)
        strip = self.subnav.get_by_role("link", name=pattern)
        shortcut = self.page.locator(KindleStoreLocators.NAV_LINK).filter(
            has_text=pattern
        )
        return heading.or_(strip).or_(shortcut)

    def _kindle_ready(self) -> bool:
        # The first response can keep the node and a Kindle shortcut with a blank title.
        # The painted store has a title and a visible Kindle label.
        try:
            url = self.page.url or ""
            title = self.page.title() or ""
            if not re.search(r"node=154606011|Kindle-eBooks", url, re.I):
                return False
            if not re.search(r"Kindle|Books", title, re.I):
                return False
            label = self._kindle_label().locator("visible=true")
            return label.count() > 0 and label.first.is_visible()
        except Exception:
            return False

    def open_kindle_store(self) -> None:
        # Step 1: Open the Kindle eBooks store.
        # The first response is sometimes a shell with no label.
        self.open(KindleStoreLocators.URL)
        for _ in range(2):
            if self._kindle_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        self.expect_kindle_store()

    def expect_kindle_store(self) -> None:
        # Step 2: The Kindle eBooks store is showing, not a bot checkpoint.
        # Amazon keeps the browse node, or redirects into the books store.
        expect(self.page).to_have_url(
            re.compile(r"node=154606011|Kindle-eBooks", re.I)
        )
        # The classic title says Kindle. The books-store redirect says Books.
        self.expect_title(re.compile(r"Kindle|Books", re.I))
        expect(self._kindle_label().locator("visible=true").first).to_be_visible()
