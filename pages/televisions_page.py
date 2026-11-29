import re

from playwright.sync_api import Page, expect

from locators.televisions_locators import TelevisionsLocators
from pages.base_page import BasePage

# Departments that stay in the Televisions strip. Seasonal tiles rotate.
CORE_CATEGORIES = [
    "Televisions",
    "Blu-ray Players",
    "Streaming Media Players",
    "Home Theater Systems",
]


class TelevisionsPage(BasePage):
    """Amazon Televisions: store categories, then a priced streaming player."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.subnav = page.locator(TelevisionsLocators.SUBNAV)

    def _store_heading(self):
        return self.page.get_by_role(
            "heading", name=re.compile(r"^\s*Televisions\s*$", re.I)
        )

    def _televisions_ready(self) -> bool:
        # The store title says Televisions, and the category strip has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Televisions", title, re.I):
                return False
            heading = self._store_heading()
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self.subnav.count() > 0 and self.subnav.is_visible()
        except Exception:
            return False

    def open_televisions(self) -> None:
        # Step 1: Open the Televisions store.
        # The first response is sometimes a shell with no category strip.
        self.open(TelevisionsLocators.URL)
        for _ in range(2):
            if self._televisions_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: The Televisions store is showing, not a bot checkpoint.
        # The page heading says "Televisions".
        expect(self.page).to_have_url(re.compile(r"node=172659(?:&|$)"))
        self.expect_title(re.compile(r"Televisions", re.I))
        expect(self._store_heading().first).to_be_visible()
        expect(self.subnav).to_be_visible()

    def _category_link(self, name: str):
        # Link text includes surrounding whitespace. Match the strip label.
        return self.page.locator(TelevisionsLocators.SUBNAV_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def expect_core_categories(self, names: list[str] | None = None) -> None:
        # Step 1: The Televisions heading is on screen
        expect(self._store_heading().first).to_be_visible()
        # Step 2: Each core category is listed
        missing = []
        for name in names or CORE_CATEGORIES:
            link = self._category_link(name)
            if link.count() == 0:
                missing.append(name)
        assert not missing, f"Missing Televisions categories: {missing}"
