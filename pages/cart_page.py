import re

from playwright.sync_api import Page, expect

from locators.cart_locators import CartLocators
from locators.home_locators import SearchLocators
from pages.base_page import BasePage

# The empty-cart heading. The links under it change with the season.
EMPTY_CART = re.compile(r"cart is empty", re.I)


class CartPage(BasePage):
    """Header cart on a fresh session: the cart page with nothing in it."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cart_link = page.locator(CartLocators.HEADER_LINK)
        self.cart_count = page.locator(CartLocators.HEADER_COUNT)
        self.active_items = page.locator(CartLocators.ACTIVE_ITEM)

    def open_from_header(self) -> None:
        # Step 1: Open Amazon home and wait for the search box
        self.open()
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        # Step 2: The header cart is on screen. Nothing has been added.
        expect(self.cart_link).to_be_visible()
        expect(self.cart_count).to_be_visible()
        href = self.cart_link.get_attribute("href") or "/gp/cart/view.html"
        self.cart_link.click()
        # Step 3: Land on the cart. Follow the href if the click stays on home.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.expect_url_or_follow(re.compile(r"cart", re.I), href)

    def expect_empty(self) -> None:
        # The cart page is showing, the badge is still 0, and no line item is listed.
        expect(self.page).to_have_url(re.compile(r"cart", re.I))
        expect(self.cart_count).to_be_visible()
        expect(self.cart_count).to_have_text(re.compile(r"^\s*0\s*$"))
        expect(self.page.get_by_text(EMPTY_CART).first).to_be_visible()
        assert self.active_items.count() == 0, "Empty cart listed an active item"
