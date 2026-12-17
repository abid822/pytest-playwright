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

    def _on_store_url(self) -> bool:
        return (
            re.search(r"node=154606011|Kindle-eBooks", self.page.url or "", re.I)
            is not None
        )

    def _has_store_title(self) -> bool:
        return re.search(r"Kindle|Books", self.page.title() or "", re.I) is not None

    def _kindle_ready(self) -> bool:
        # The first response can keep the node and a Kindle shortcut with a blank title.
        # The painted store has a title and a visible Kindle label.
        try:
            if not self._on_store_url() or not self._has_store_title():
                return False
            label = self._kindle_label().locator("visible=true")
            return label.count() > 0 and label.first.is_visible()
        except Exception:
            return False

    def _open_store_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the store URL needs a reload to paint.
        if self._on_store_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(KindleStoreLocators.URL, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_store_url():
            self.page.goto(KindleStoreLocators.URL, wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        if self._on_store_url() and not self._has_store_title():
            try:
                self.page.wait_for_function(
                    "() => /kindle|books/i.test((document.title || '').trim())",
                    timeout=8000,
                )
            except Exception:
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()

    def open_kindle_store(self) -> None:
        # Step 1: Open the Kindle eBooks store.
        # The first response is sometimes a shell with no label.
        self.open(KindleStoreLocators.URL)
        for _ in range(3):
            if self._kindle_ready():
                break
            self._open_store_again()
        self.expect_kindle_store()

    def expect_kindle_store(self) -> None:
        # Step 2: The Kindle eBooks store is showing, not a bot checkpoint.
        # Amazon keeps the browse node, or redirects into the books store.
        expect(self.page).to_have_url(
            re.compile(r"node=154606011|Kindle-eBooks", re.I)
        )
        # The classic title says Kindle. The books-store redirect says Books.
        # A blank title is the shell. The visible Kindle label is the check then.
        # expect_title skips that shell, which would hide a real page.
        title = self.page.title() or ""
        if title.strip():
            assert re.search(r"Kindle|Books", title, re.I), (
                f"Unexpected title: {title!r}"
            )
        expect(self._kindle_label().locator("visible=true").first).to_be_visible()
