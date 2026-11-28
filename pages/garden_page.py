import re

from playwright.sync_api import Page, expect

from locators.garden_locators import GardenLocators
from pages.base_page import BasePage

# Tiles that stay under Shop by category. Seasonal deals rotate.
CORE_CATEGORIES = [
    "Garden tools",
    "Grills",
    "Patio heaters",
    "Outdoor storage",
]


class GardenPage(BasePage):
    """Patio, Lawn & Garden: store categories, then a priced Outdoor storage product."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _garden_heading(self):
        return self.page.get_by_role(
            "heading", name=re.compile(r"^\s*Patio, Lawn & Garden\s*$", re.I)
        )

    def _garden_ready(self) -> bool:
        # The store title says Patio, Lawn & Garden, and a category tile has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Patio, Lawn & Garden", title, re.I):
                return False
            heading = self._garden_heading()
            if heading.count() == 0 or not heading.first.is_visible():
                return False
            return self.page.locator(GardenLocators.CATEGORY_LINK).count() > 0
        except Exception:
            return False

    def open_garden(self) -> None:
        # Step 1: Open the Patio, Lawn & Garden store.
        # The first response is sometimes a shell with no category tiles.
        self.open(GardenLocators.URL)
        for _ in range(2):
            if self._garden_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: The Patio, Lawn & Garden store is showing, not a bot checkpoint.
        # The page heading says "Patio, Lawn & Garden".
        expect(self.page).to_have_url(re.compile(r"node=2972638011(?:&|$)"))
        self.expect_title(re.compile(r"Patio, Lawn & Garden", re.I))
        expect(self._garden_heading().first).to_be_visible()
        expect(
            self.page.get_by_role(
                "heading", name=re.compile(r"^\s*Shop by category\s*$", re.I)
            ).first
        ).to_be_visible()

    def _category_link(self, name: str):
        # Link text includes surrounding whitespace. Match the tile label.
        return self.page.locator(GardenLocators.CATEGORY_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def expect_core_categories(self, names: list[str] | None = None) -> None:
        # Step 1: The Patio, Lawn & Garden heading is on screen
        expect(self._garden_heading().first).to_be_visible()
        # Step 2: Each core category is listed
        missing = []
        for name in names or CORE_CATEGORIES:
            link = self._category_link(name)
            if link.count() == 0:
                missing.append(name)
        assert not missing, f"Missing Patio, Lawn & Garden categories: {missing}"

    def _category_heading(self, name: str):
        return self.page.get_by_role(
            "heading", name=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )

    def _category_ready(self, name: str) -> bool:
        try:
            title = self.page.title() or ""
            if not re.search(re.escape(name), title, re.I):
                return False
            heading = self._category_heading(name)
            return heading.count() > 0 and heading.first.is_visible()
        except Exception:
            return False

    def open_category(self, name: str) -> None:
        # Step 1: Open that category from the shop tiles
        link = self._category_link(name)
        expect(link).to_be_visible()
        href = link.get_attribute("href") or ""
        match = re.search(r"node=(\d+)", href)
        assert match, f"{name} category link has no node"
        node = match.group(1)
        link.click()
        # Step 2: If the click does not leave the landing page, follow the href
        self.expect_url_or_follow(re.compile(rf"node={node}(?:&|$)"), href)
        # The click sometimes lands on a shell: right URL, empty title.
        # A reload paints the category. A second goto of the same href does not.
        if not self._category_ready(name):
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(rf"node={node}(?:&|$)"))
        self.expect_title(re.compile(re.escape(name), re.I))
        expect(self._category_heading(name).first).to_be_visible()

    def expect_priced_product(self) -> None:
        # A product card on the category page shows a dollar price.
        price = self.page.locator(GardenLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Patio, Lawn & Garden product has no price: {text!r}"
        )
