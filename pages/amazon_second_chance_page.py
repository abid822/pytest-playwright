import re

from playwright.sync_api import Page, expect

from locators.amazon_second_chance_locators import AmazonSecondChanceLocators
from pages.base_page import BasePage

# /amazonsecondchance redirects to the Second Chance browse node.
SECOND_CHANCE_URL = re.compile(
    r"amazon\.com/(?:amazonsecondchance(?:/|$|\?)|b[/?].*node=70673024011)",
    re.I,
)
SECOND_CHANCE_NAME = re.compile(r"Second\s+Chance", re.I)
# Visible link text or href for Trade-In, Renewed, or Resale / Warehouse.
PROGRAM_TEXT = re.compile(
    r"trade[- ]?in|amazon\s+renewed|\brenewed\b|amazon\s+resale|"
    r"\bresale\b|warehouse",
    re.I,
)
PROGRAM_HREF = re.compile(
    r"trade[-_]?in|recycleAndTradeInItems|renewed|resale|warehouse|"
    r"node=9187220011|node=12653393011|node=10158976011",
    re.I,
)
SIGNIN_PATH = re.compile(r"/(?:ap/signin|gp/sign-in|ap/register)(?:/|$)", re.I)


class AmazonSecondChancePage(BasePage):
    """Amazon Second Chance: landing URL, name, and a core program link."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _second_chance_name(self):
        # A heading, the header department label, or visible store name text.
        # The live landing titles the document All Departments.
        heading = self.page.get_by_role("heading", name=SECOND_CHANCE_NAME)
        search = self.page.locator(AmazonSecondChanceLocators.SEARCH_LABEL).filter(
            has_text=SECOND_CHANCE_NAME
        )
        named = self.page.locator(AmazonSecondChanceLocators.STORE_HEADING).filter(
            has_text=SECOND_CHANCE_NAME
        )
        return heading.or_(search).or_(named)

    def _program_links(self):
        # Trade-in tile, Renewed, or Resale / Warehouse. Pre-owned is the
        # Renewed and Resale gateway when those names are not on the landing.
        by_text = self.page.get_by_role("link", name=PROGRAM_TEXT)
        trade_in = self.page.locator(AmazonSecondChanceLocators.TRADE_IN_LINK)
        renewed = self.page.locator(AmazonSecondChanceLocators.RENEWED_LINK)
        resale = self.page.locator(AmazonSecondChanceLocators.RESALE_LINK)
        preowned = self.page.locator(AmazonSecondChanceLocators.PREOWNED_LINK)
        return by_text.or_(trade_in).or_(renewed).or_(resale).or_(preowned)

    def _on_second_chance_url(self) -> bool:
        url = self.page.url or ""
        return "amazon.com" in url.lower() and SECOND_CHANCE_URL.search(url) is not None

    def _on_sign_in(self) -> bool:
        url = (self.page.url or "").lower()
        return SIGNIN_PATH.search(url) is not None

    def _has_second_chance_name(self) -> bool:
        title = self.page.title() or ""
        if SECOND_CHANCE_NAME.search(title):
            return True
        try:
            name = self._second_chance_name().locator("visible=true")
            return name.count() > 0 and name.first.is_visible()
        except Exception:
            return False

    def _program_link_visible(self) -> bool:
        try:
            links = self.page.locator("a").locator("visible=true")
            count = min(links.count(), 80)
            for index in range(count):
                link = links.nth(index)
                text = " ".join((link.inner_text() or "").split())
                href = link.get_attribute("href") or ""
                aria = link.get_attribute("aria-label") or ""
                blob = f"{text} {href} {aria}"
                if PROGRAM_TEXT.search(blob) or PROGRAM_HREF.search(href):
                    if link.is_visible():
                        return True
            fallback = self._program_links().locator("visible=true")
            return fallback.count() > 0 and fallback.first.is_visible()
        except Exception:
            return False

    def _second_chance_ready(self) -> bool:
        # The first response is sometimes a shell with no Second Chance mark.
        # A sign-in redirect is not the landing page.
        try:
            if self._on_sign_in() or not self._on_second_chance_url():
                return False
            if not self._has_second_chance_name():
                return False
            return self._program_link_visible()
        except Exception:
            return False

    def _open_second_chance_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the Second Chance URL needs a reload to paint.
        if self._on_second_chance_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(
                AmazonSecondChanceLocators.URL, wait_until="domcontentloaded"
            )
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_second_chance_url() and not self._on_sign_in():
            self.page.goto(
                AmazonSecondChanceLocators.URL, wait_until="domcontentloaded"
            )
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        if self._on_second_chance_url() and not (self.page.title() or "").strip():
            try:
                self.page.wait_for_function(
                    "() => (document.title || '').trim().length > 0",
                    timeout=8000,
                )
            except Exception:
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()

    def open_amazon_second_chance(self) -> None:
        # Step 1: Open the Amazon Second Chance page.
        # Amazon redirects /amazonsecondchance to the Second Chance browse node.
        # The first response is sometimes a shell with no Second Chance mark.
        self.open(AmazonSecondChanceLocators.URL)
        for _ in range(3):
            if self._second_chance_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            if self._on_second_chance_url() and not self._has_second_chance_name():
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()
            else:
                self._open_second_chance_again()

    def expect_second_chance_url(self) -> None:
        # The URL stays on amazon.com and points at Second Chance or the browse node.
        expect(self.page).to_have_url(re.compile(r"amazon\.com", re.I))
        expect(self.page).to_have_url(SECOND_CHANCE_URL)

    def expect_second_chance_name(self) -> None:
        # A visible heading, department label, or the page title names Second Chance.
        title = self.page.title() or ""
        if SECOND_CHANCE_NAME.search(title):
            name = self._second_chance_name().locator("visible=true")
            if name.count() > 0 and name.first.is_visible():
                expect(name.first).to_be_visible()
            return
        expect(self._second_chance_name().locator("visible=true").first).to_be_visible()

    def expect_core_program_link(self) -> None:
        # A visible link names Trade-In, Amazon Renewed, or Amazon Resale / Warehouse.
        links = self.page.locator("a").locator("visible=true")
        count = min(links.count(), 80)
        for index in range(count):
            link = links.nth(index)
            text = " ".join((link.inner_text() or "").split())
            href = link.get_attribute("href") or ""
            aria = link.get_attribute("aria-label") or ""
            blob = f"{text} {href} {aria}"
            if PROGRAM_TEXT.search(blob) or PROGRAM_HREF.search(href):
                expect(link).to_be_visible()
                return
        expect(self._program_links().locator("visible=true").first).to_be_visible()
