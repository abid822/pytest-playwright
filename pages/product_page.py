import re

import pytest
from playwright.sync_api import Page, expect

from locators.home_locators import SearchLocators
from locators.product_locators import ProductLocators
from pages.base_page import BasePage


class ProductPage(BasePage):
    """Product detail page opened from a search result."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.results = page.locator(SearchLocators.PRODUCT_CARDS)

    def _skip_card(self, card) -> bool:
        if card.get_by_text(re.compile(r"^Sponsored$")).count() > 0:
            return True
        if card.get_by_text(re.compile(r"Currently unavailable", re.I)).count() > 0:
            return True
        return False

    def open_first_result(self) -> None:
        # Step 1: Results are on screen. A bot checkpoint skips the test.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        try:
            expect(self.results.first).to_be_visible()
        except AssertionError:
            if self.results.count() == 0:
                pytest.skip("Amazon did not render search results")
            raise
        # Step 2: Open the first organic product. Sponsored cards are skipped.
        for i in range(min(self.results.count(), 12)):
            card = self.results.nth(i)
            if self._skip_card(card):
                continue
            link = card.locator(ProductLocators.RESULT_LINK).first
            if link.count() == 0:
                continue
            href = link.get_attribute("href") or ""
            link.scroll_into_view_if_needed()
            expect(link).to_be_visible()
            link.click()
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
            # Step 3: If the click does not leave search, follow the product href
            try:
                expect(self.page).to_have_url(re.compile(r"/dp/"), timeout=8000)
            except AssertionError:
                if href.startswith("/"):
                    href = "https://www.amazon.com" + href
                assert href, "Search result has no product link"
                self.page.goto(href, wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()
            if "/ap/signin" in (self.page.url or ""):
                pytest.skip("Amazon asked for sign-in instead of the product")
            expect(self.page).to_have_url(re.compile(r"/dp/"))
            return
        raise AssertionError("No organic search result could be opened")

    def expect_title_price_and_add_to_cart(self) -> None:
        # The desktop buy box shows a title, a dollar price, and Add to cart.
        title = self.page.locator(ProductLocators.TITLE).first
        expect(title).to_be_visible()
        text = " ".join((title.inner_text() or "").split())
        assert len(text) > 3, f"Product title is empty: {text!r}"

        price = self.page.locator(ProductLocators.PRICE).first
        expect(price).to_be_visible()
        price_text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", price_text), (
            f"Product has no price: {price_text!r}"
        )

        add = self.page.locator(ProductLocators.ADD_TO_CART).first
        expect(add).to_be_visible()

    def expect_title_and_add_to_cart(self) -> None:
        # The desktop buy box shows a title and Add to cart.
        expect(self.page).to_have_url(re.compile(r"/dp/"))
        title = self.page.locator(ProductLocators.TITLE).first
        expect(title).to_be_visible()
        text = " ".join((title.inner_text() or "").split())
        assert len(text) > 3, f"Product title is empty: {text!r}"
        add = self._add_to_cart_control()
        expect(add).to_be_visible()

    def _first_visible(self, locator, limit: int = 8):
        total = min(locator.count(), limit)
        for i in range(total):
            item = locator.nth(i)
            try:
                if item.is_visible() and item.is_enabled():
                    return item
            except Exception:
                continue
        return None

    def _add_to_cart_control(self):
        labeled = self.page.locator(ProductLocators.ADD_TO_CART)
        visible = self._first_visible(labeled)
        if visible is not None:
            return visible
        by_role = self.page.get_by_role(
            "button", name=re.compile(r"^Add to cart$", re.I)
        )
        visible_role = self._first_visible(by_role)
        if visible_role is not None:
            return visible_role
        submit = self.page.locator(ProductLocators.ADD_TO_CART_SUBMIT)
        visible_submit = self._first_visible(submit)
        if visible_submit is not None:
            return visible_submit
        return labeled.first

    def _protection_dismiss_control(self):
        named = self.page.get_by_role(
            "button",
            name=re.compile(
                r"No thanks|No, thanks|Skip|Decline coverage|Continue without",
                re.I,
            ),
        )
        visible_named = self._first_visible(named)
        if visible_named is not None:
            return visible_named
        links = self.page.get_by_role(
            "link",
            name=re.compile(r"No thanks|No, thanks|Skip|Decline coverage", re.I),
        )
        visible_link = self._first_visible(links)
        if visible_link is not None:
            return visible_link
        loc = self.page.locator(ProductLocators.PROTECTION_DISMISS)
        return self._first_visible(loc)

    def dismiss_protection_plan(self) -> None:
        # Optional warranty or protection side sheet. Missing sheet is fine.
        for _ in range(3):
            control = self._protection_dismiss_control()
            if control is None:
                return
            try:
                control.click(timeout=4000)
            except Exception:
                return
            self.wait_for_page_load()
            self.dismiss_continue_shopping()

    def add_to_cart(self) -> None:
        # Step 1: Title and Add to cart are on the detail page
        self.expect_title_and_add_to_cart()
        add = self._add_to_cart_control()
        add.scroll_into_view_if_needed()
        try:
            expect(add).to_be_visible()
            expect(add).to_be_enabled()
            add.click()
        except Exception:
            add.click(force=True, timeout=5000)
        # Step 2: Wait for the confirmation, then drop a protection plan if shown
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.dismiss_protection_plan()

    def _confirmation_url(self) -> bool:
        url = (self.page.url or "").lower()
        return any(
            part in url
            for part in ("/cart", "smart-wagon", "/gp/huc/", "huc/view")
        )

    def _added_to_cart_text_visible(self) -> bool:
        heading = self.page.get_by_text(
            re.compile(r"Added to (?:your )?Cart", re.I)
        )
        try:
            return heading.count() > 0 and heading.first.is_visible()
        except Exception:
            return False

    def expect_added_to_cart(self) -> None:
        # Added to Cart copy, or the cart / smart-wagon confirmation view.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self.dismiss_protection_plan()
        confirmation = self.page.locator(ProductLocators.ADDED_TO_CART)
        try:
            if self._confirmation_url() or self._added_to_cart_text_visible():
                return
            expect(confirmation.first).to_be_visible(timeout=8000)
            return
        except AssertionError:
            pass
        self.dismiss_protection_plan()
        if self._confirmation_url() or self._added_to_cart_text_visible():
            return
        go = self.page.get_by_role(
            "link", name=re.compile(r"^Go to Cart$", re.I)
        )
        try:
            expect(go.first).to_be_visible(timeout=5000)
            return
        except AssertionError:
            pass
        expect(
            self.page.get_by_text(re.compile(r"Added to (?:your )?Cart", re.I)).first
        ).to_be_visible()
