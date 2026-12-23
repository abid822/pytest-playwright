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
        self.delete_input = page.locator(CartLocators.DELETE_INPUT)
        self.delete_trash = page.locator(CartLocators.DELETE_TRASH)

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

    def open_cart_from_header(self) -> None:
        # Header cart on the current page. An add-to-cart sheet can cover it.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self._dismiss_cart_overlays()
        expect(self.cart_link).to_be_visible()
        href = self.cart_link.get_attribute("href") or "/gp/cart/view.html"
        try:
            self.cart_link.click(timeout=8000)
        except Exception:
            self._open_href(href)
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.expect_url_or_follow(re.compile(r"cart", re.I), href)

    def expect_has_items(self) -> None:
        # Cart page lists at least one active product row.
        expect(self.page).to_have_url(re.compile(r"cart", re.I))
        expect(self.active_items.first).to_be_visible()
        assert self.active_items.count() >= 1, "Cart listed no active items"

    def remove_first_item(self) -> None:
        # Click Delete or the trash decrement, then reload so the empty cart renders.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.active_items.first).to_be_visible()
        for _ in range(6):
            if self._cart_badge_count() == 0:
                break
            control = self._visible_delete_control()
            assert control is not None, "Cart line item has no delete control"
            control.scroll_into_view_if_needed()
            expect(control).to_be_visible()
            control.click()
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
            try:
                expect(self.cart_count).to_have_text(re.compile(r"^\s*0\s*$"), timeout=8000)
                break
            except AssertionError:
                continue
        expect(self.cart_count).to_have_text(re.compile(r"^\s*0\s*$"))
        # Amazon keeps a "was removed" row until the cart page is loaded again.
        self.page.reload(wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(r"cart", re.I))

    def _dismiss_cart_overlays(self) -> None:
        skip = self.page.get_by_role(
            "button", name=re.compile(r"No thanks|Skip|Decline coverage", re.I)
        )
        try:
            if skip.count() and skip.first.is_visible():
                skip.first.click()
                self.wait_for_page_load()
        except Exception:
            return

    def _cart_badge_count(self) -> int:
        if self.cart_count.count() == 0:
            return 0
        text = " ".join((self.cart_count.first.text_content() or "").split())
        return int(text) if text.isdigit() else 0

    def _visible_delete_control(self):
        # Prefer the Delete submit, then the trash / decrement button.
        for locator in (self.delete_input, self.delete_trash):
            try:
                expect(locator.first).to_be_visible(timeout=5000)
            except AssertionError:
                pass
            try:
                count = locator.count()
            except Exception:
                continue
            for i in range(count):
                control = locator.nth(i)
                try:
                    if control.is_visible():
                        return control
                except Exception:
                    continue
        item = self.active_items.first
        fallback = item.get_by_role("button", name=re.compile(r"Delete|Remove", re.I)).or_(
            item.locator("input[value='Delete'], button[aria-label*='Delete']")
        )
        try:
            if fallback.count() and fallback.first.is_visible():
                return fallback.first
        except Exception:
            return None
        return None
