import re

from playwright.sync_api import Page, expect

from locators.climate_pledge_friendly_locators import ClimatePledgeFriendlyLocators
from pages.base_page import BasePage

# /climatepledgefriendly redirects to the Climate Pledge Friendly browse node.
STORE_URL = re.compile(
    r"amazon\.com/(?:climatepledgefriendly|Climate-Pledge-Friendly(?:/|$)|"
    r"b[/?].*node=21221607011)",
    re.I,
)
STORE_NAME = re.compile(r"Climate\s+Pledge\s+Friendly", re.I)
CATEGORY_URL = re.compile(
    r"amazon\.com/.*node=21221608011",
    re.I,
)
CATEGORY_HEADING = re.compile(
    r"Sustainability Features|Animal welfare|Biodiversity|Carbon impact|"
    r"Energy efficiency|Organic content",
    re.I,
)
CATEGORY_LINK_NAME = re.compile(r"^\s*Sustainability Features\s*$", re.I)
STORE_CATEGORY_NAME = re.compile(
    r"^\s*(?:Shop|Sustainability Features)\s*$",
    re.I,
)


class ClimatePledgeFriendlyPage(BasePage):
    """Climate Pledge Friendly: store name, then Sustainability Features."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _store_name(self):
        # A heading, the store logo, or the header department label.
        # The live landing titles the hero around sustainability features.
        heading = self.page.get_by_role("heading", name=STORE_NAME)
        logo = self.page.locator(ClimatePledgeFriendlyLocators.STORE_LOGO)
        search = self.page.locator(ClimatePledgeFriendlyLocators.SEARCH_LABEL).filter(
            has_text=STORE_NAME
        )
        named = self.page.get_by_text(STORE_NAME)
        return heading.or_(logo).or_(search).or_(named)

    def _store_category_link(self):
        # Shop and Sustainability Features stay in the store strip.
        by_role = self.page.get_by_role("link", name=STORE_CATEGORY_NAME)
        shop = self.page.locator(ClimatePledgeFriendlyLocators.SHOP_LINK)
        features = self.page.locator(ClimatePledgeFriendlyLocators.CATEGORY_LINK)
        return by_role.or_(shop).or_(features)

    def _category_link(self):
        by_role = self.page.get_by_role("link", name=CATEGORY_LINK_NAME)
        by_href = self.page.locator(ClimatePledgeFriendlyLocators.CATEGORY_LINK)
        return by_role.or_(by_href)

    def _category_heading(self):
        heading = self.page.get_by_role("heading", name=CATEGORY_HEADING)
        named = self.page.get_by_text(re.compile(r"^\s*Sustainability Features\s*$", re.I))
        return heading.or_(named)

    def _on_store_url(self) -> bool:
        url = self.page.url or ""
        return "amazon.com" in url.lower() and STORE_URL.search(url) is not None

    def _store_ready(self) -> bool:
        # The first response is sometimes a shell with no store mark.
        try:
            if not self._on_store_url():
                return False
            name = self._store_name().locator("visible=true")
            if name.count() == 0 or not name.first.is_visible():
                return False
            category = self._store_category_link().locator("visible=true")
            return category.count() > 0 and category.first.is_visible()
        except Exception:
            return False

    def _open_store_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the store URL needs a reload to paint.
        if self._on_store_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(
                ClimatePledgeFriendlyLocators.URL, wait_until="domcontentloaded"
            )
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_store_url():
            self.page.goto(
                ClimatePledgeFriendlyLocators.URL, wait_until="domcontentloaded"
            )
            self.wait_for_page_load()
            self.dismiss_continue_shopping()

    def open_climate_pledge_friendly(self) -> None:
        # Step 1: Open the Climate Pledge Friendly store.
        # Amazon redirects /climatepledgefriendly to the store browse node.
        # The first response is sometimes a shell with no store mark.
        self.open(ClimatePledgeFriendlyLocators.URL)
        for _ in range(3):
            if self._store_ready():
                break
            self._open_store_again()
        # Step 2: The Climate Pledge Friendly store is showing, not a bot checkpoint.
        expect(self.page).to_have_url(re.compile(r"amazon\.com", re.I))
        expect(self.page).to_have_url(STORE_URL)
        expect(self._store_name().locator("visible=true").first).to_be_visible()

    def expect_store_name(self) -> None:
        # Visible heading, logo, or department label names Climate Pledge Friendly.
        expect(self._store_name().locator("visible=true").first).to_be_visible()

    def expect_shopping_category(self) -> None:
        # At least one store category link is on screen.
        link = self._store_category_link().locator("visible=true").first
        expect(link).to_be_visible()

    def _category_ready(self) -> bool:
        try:
            if CATEGORY_URL.search(self.page.url or "") is None:
                return False
            heading = self._category_heading().locator("visible=true")
            return heading.count() > 0 and heading.first.is_visible()
        except Exception:
            return False

    def open_category(self) -> None:
        # Step 1: Open Sustainability Features from the store strip.
        link = self._category_link().locator("visible=true").first
        link.scroll_into_view_if_needed()
        expect(link).to_be_visible()
        href = link.get_attribute("href") or "https://www.amazon.com/b?node=21221608011"
        link.click()
        # Step 2: If the click does not leave the landing page, follow the href.
        self.expect_url_or_follow(CATEGORY_URL, href)
        # The click sometimes lands on a shell: right URL, empty category.
        # A reload paints the category. A second goto of the same href does not.
        if not self._category_ready():
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(r"amazon\.com", re.I))
        expect(self.page).to_have_url(CATEGORY_URL)
        expect(self._category_heading().locator("visible=true").first).to_be_visible()
