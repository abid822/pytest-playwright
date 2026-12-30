import re

from playwright.sync_api import Page, expect

from locators.home_locators import SearchLocators
from locators.legal_locators import LegalLocators
from pages.base_page import BasePage

# Help article path. Amazon may add a ref segment or extra query keys.
HELP_URL = re.compile(r"/gp/help/customer/display\.html", re.I)
CONDITIONS_HEADING = re.compile(r"^\s*Conditions of Use\s*$", re.I)
PRIVACY_HEADING = re.compile(r"Privacy Notice", re.I)
CONDITIONS_LINK = re.compile(r"^\s*Conditions of Use\s*$", re.I)
PRIVACY_LINK = re.compile(r"^\s*Privacy Notice\s*$", re.I)


class LegalPage(BasePage):
    """Amazon Conditions of Use and Privacy Notice from the home footer."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.footer = page.locator(LegalLocators.FOOTER)
        self.search_input = page.locator(SearchLocators.SEARCH_INPUT).first

    def open_home(self) -> None:
        # Step 1: Load Amazon home, then wait until the search box is ready.
        self.open()
        self.wait_for_search_box(self.search_input)

    def _footer_link(self, name: re.Pattern):
        # Classic columns and the short legal card both expose these links.
        return self.footer.get_by_role("link", name=name)

    def scroll_to_footer(self) -> None:
        # Heads and legal links below the fold are not ready until the footer lays out.
        expect(self.footer).to_be_visible()
        self.footer.scroll_into_view_if_needed()
        self.page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")

    def _click_footer_link(self, name: re.Pattern, fallback_href: str) -> None:
        self.scroll_to_footer()
        link = self._footer_link(name).locator("visible=true").first
        expect(link).to_be_visible()
        href = link.get_attribute("href") or fallback_href
        link.scroll_into_view_if_needed()
        link.click()
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.expect_url_or_follow(HELP_URL, href)

    def open_conditions_of_use(self) -> None:
        # Step 1: Scroll to the footer and open Conditions of Use.
        self._click_footer_link(
            CONDITIONS_LINK,
            f"{LegalLocators.HELP_PATH}?nodeId={LegalLocators.CONDITIONS_NODE_ID}",
        )

    def open_privacy_notice(self) -> None:
        # Step 1: Scroll to the footer and open Privacy Notice.
        self._click_footer_link(
            PRIVACY_LINK,
            f"{LegalLocators.HELP_PATH}?nodeId={LegalLocators.PRIVACY_NODE_ID}",
        )

    def _expect_help_article(self, heading: re.Pattern) -> None:
        # Help article path is required. Classic nodeIds (508088 / 468496)
        # may appear, or Amazon may rewrite them; the heading names the article.
        expect(self.page).to_have_url(HELP_URL)
        expect(
            self.page.get_by_role("heading", name=heading).locator("visible=true").first
        ).to_be_visible()

    def expect_conditions_of_use(self) -> None:
        # Help URL, and Conditions of Use as a visible heading.
        self._expect_help_article(CONDITIONS_HEADING)

    def expect_privacy_notice(self) -> None:
        # Help URL, and a visible heading that contains Privacy Notice.
        self._expect_help_article(PRIVACY_HEADING)
