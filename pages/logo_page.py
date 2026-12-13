import re

from playwright.sync_api import Page, expect

from locators.cart_locators import CartLocators
from locators.home_locators import SearchLocators
from locators.logo_locators import LogoLocators
from pages.base_page import BasePage

# Home after the logo click. Amazon often keeps a ref=nav_logo path or query.
HOME_URL = re.compile(
    r"https://www\.amazon\.com/(?:ref=nav_logo/?)?(?:\?.*)?$",
    re.I,
)


class LogoPage(BasePage):
    """Header Amazon logo: from another page, it returns to home."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.logo = page.locator(LogoLocators.LOGO).first
        self.search_input = page.locator(SearchLocators.SEARCH_INPUT).first

    def open_away_from_home(self) -> None:
        # Step 1: Open Amazon home. A direct cart URL can be the error page.
        self.open()
        self.wait_for_search_box(self.search_input)
        # Step 2: Open the cart from the header so the logo has somewhere to go.
        cart = self.page.locator(CartLocators.HEADER_LINK)
        expect(cart).to_be_visible()
        href = cart.get_attribute("href") or "/gp/cart/view.html"
        cart.click()
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.expect_url_or_follow(re.compile(r"cart", re.I), href)
        expect(self.logo).to_be_visible()
        expect(self.logo).to_have_accessible_name(re.compile(r"Amazon", re.I))

    def click_logo_and_expect_home(self) -> None:
        # Step 1: Click the header logo
        expect(self.logo).to_be_visible()
        expect(self.logo).to_be_enabled()
        href = self.logo.get_attribute("href") or "/"
        self.logo.click()
        # Step 2: Home is showing, with the search box. Follow the href if needed.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.expect_url_or_follow(HOME_URL, href)
        self.wait_for_search_box(self.search_input)
