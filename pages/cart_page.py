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
        self.subtotal_label = page.locator(CartLocators.SUBTOTAL_LABEL)
        self.save_for_later = page.locator(CartLocators.SAVE_FOR_LATER)
        self.saved_items = page.locator(CartLocators.SAVED_ITEM)
        self.saved_heading = page.locator(CartLocators.SAVED_HEADING)
        self.move_to_cart = page.locator(CartLocators.MOVE_TO_CART)
        self._expected_item_quantity = 0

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

    def cart_badge_count(self) -> int:
        # Header badge (#nav-cart-count) as an integer.
        expect(self.cart_count).to_be_visible()
        return self._cart_badge_count()

    def first_item_quantity(self) -> int:
        # Quantity shown on the first active cart line.
        item = self.active_items.first
        expect(item).to_be_visible()
        quantity = self._read_item_quantity(item)
        assert quantity >= 1, "First cart item has no readable quantity"
        return quantity

    def increment_first_item_quantity(self) -> None:
        # Raise the first active item by 1. Prefer the + stepper, then the dropdown.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self._dismiss_cart_overlays()
        item = self.active_items.first
        expect(item).to_be_visible()
        before_qty = self.first_item_quantity()
        before_badge = self._cart_badge_count()
        self._expected_item_quantity = before_qty + 1
        increment = self._visible_increment_control(item)
        if increment is not None:
            increment.scroll_into_view_if_needed()
            expect(increment).to_be_visible()
            increment.click()
        else:
            self._select_item_quantity(item, before_qty + 1)
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expected_badge = before_badge + 1
        try:
            expect(self.cart_count).to_have_text(
                re.compile(rf"^\s*{expected_badge}\s*$"), timeout=12000
            )
        except AssertionError:
            # Ajax can leave the old badge until the cart page is loaded again.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
            expect(self.page).to_have_url(re.compile(r"cart", re.I))
            expect(self.active_items.first).to_be_visible()

    def expect_quantity_increased(self, previous_badge: int) -> None:
        # Badge is previous + 1, the line quantity matches, and the subtotal
        # names that item count when Amazon shows the label.
        expected = previous_badge + 1
        expect(self.page).to_have_url(re.compile(r"cart", re.I))
        expect(self.cart_count).to_be_visible()
        expect(self.cart_count).to_have_text(re.compile(rf"^\s*{expected}\s*$"))
        expect(self.active_items.first).to_be_visible()
        shown = self.first_item_quantity()
        target = self._expected_item_quantity or expected
        assert shown == target, (
            f"First item quantity is {shown}, expected {target}"
        )
        self._expect_subtotal_item_count(expected)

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

    def save_first_item_for_later(self) -> None:
        # Click Save for later on the first active line, then reload so Saved for later renders.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        self._dismiss_cart_overlays()
        expect(self.active_items.first).to_be_visible()
        control = self._visible_save_for_later_control()
        assert control is not None, "Cart line item has no Save for later control"
        control.scroll_into_view_if_needed()
        expect(control).to_be_visible()
        control.click()
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        try:
            expect(self.cart_count).to_have_text(re.compile(r"^\s*0\s*$"), timeout=12000)
        except AssertionError:
            # Ajax can leave the old badge until the cart page is loaded again.
            pass
        # Amazon keeps a "was saved" row until the cart page is loaded again.
        self.page.reload(wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(r"cart", re.I))

    def expect_saved_for_later(self) -> None:
        # Active cart is empty, the badge is 0, and Saved for later lists the item.
        expect(self.page).to_have_url(re.compile(r"cart", re.I))
        expect(self.cart_count).to_be_visible()
        expect(self.cart_count).to_have_text(re.compile(r"^\s*0\s*$"))
        assert self.active_items.count() == 0, "Active cart still listed an item"
        heading = self.page.get_by_role(
            "heading", name=re.compile(r"^Saved for later$", re.I)
        )
        expect(heading.first).to_be_visible()
        saved = self._visible_saved_item()
        assert saved is not None, "Saved for later listed no items"
        expect(saved).to_be_visible()
        move = self._visible_move_to_cart_control()
        assert move is not None, "Saved for later has no Move to cart control"
        expect(move).to_be_visible()

    def _visible_save_for_later_control(self):
        # Prefer the Save for later submit on the active line.
        try:
            expect(self.save_for_later.first).to_be_visible(timeout=5000)
        except AssertionError:
            pass
        try:
            count = self.save_for_later.count()
        except Exception:
            count = 0
        for i in range(count):
            control = self.save_for_later.nth(i)
            try:
                if control.is_visible():
                    return control
            except Exception:
                continue
        item = self.active_items.first
        fallback = item.get_by_role(
            "button", name=re.compile(r"Save for later", re.I)
        ).or_(
            item.get_by_role("link", name=re.compile(r"Save for later", re.I))
        ).or_(
            item.locator("input[value='Save for later'], [data-action='save-for-later'] input")
        )
        try:
            if fallback.count() and fallback.first.is_visible():
                return fallback.first
        except Exception:
            return None
        return None

    def _visible_move_to_cart_control(self):
        try:
            expect(self.move_to_cart.first).to_be_visible(timeout=5000)
        except AssertionError:
            pass
        try:
            count = self.move_to_cart.count()
        except Exception:
            count = 0
        for i in range(count):
            control = self.move_to_cart.nth(i)
            try:
                if control.is_visible():
                    return control
            except Exception:
                continue
        named = self.page.get_by_role("button", name=re.compile(r"Move to cart", re.I)).or_(
            self.page.locator("input[value='Move to cart']")
        )
        try:
            if named.count() and named.first.is_visible():
                return named.first
        except Exception:
            return None
        return None

    def _visible_saved_item(self):
        try:
            count = self.saved_items.count()
        except Exception:
            count = 0
        for i in range(count):
            item = self.saved_items.nth(i)
            try:
                if item.is_visible():
                    return item
            except Exception:
                continue
        heading = self.page.get_by_role(
            "heading", name=re.compile(r"^Saved for later$", re.I)
        )
        try:
            if heading.count() == 0:
                return None
        except Exception:
            return None
        section = heading.first.locator(
            "xpath=ancestor::*[@id='sc-saved-cart' or @data-name='Saved Items'][1]"
        )
        candidates = section.locator(".sc-list-item, [data-asin], li")
        try:
            total = candidates.count()
        except Exception:
            total = 0
        for i in range(total):
            item = candidates.nth(i)
            try:
                if item.is_visible():
                    return item
            except Exception:
                continue
        product = heading.first.locator("xpath=following::a[contains(@href,'/gp/product/') or contains(@href,'/dp/')][1]")
        try:
            if product.count() and product.first.is_visible():
                return product.first
        except Exception:
            return None
        return None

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

    def _visible_increment_control(self, item):
        increment = item.locator(CartLocators.INCREMENT)
        try:
            count = increment.count()
        except Exception:
            count = 0
        for i in range(count):
            control = increment.nth(i)
            try:
                if control.is_visible() and control.is_enabled():
                    return control
            except Exception:
                continue
        named = item.get_by_role(
            "button", name=re.compile(r"Increase quantity|Add one|increment", re.I)
        )
        try:
            if named.count() and named.first.is_visible():
                return named.first
        except Exception:
            return None
        return None

    def _read_item_quantity(self, item) -> int:
        values = item.locator(CartLocators.QUANTITY_VALUE)
        try:
            total = min(values.count(), 8)
        except Exception:
            total = 0
        for i in range(total):
            node = values.nth(i)
            try:
                if not node.is_visible():
                    continue
            except Exception:
                continue
            text = " ".join((node.inner_text() or node.text_content() or "").split())
            found = re.search(r"\d+", text)
            if found:
                return int(found.group(0))
        select = item.locator(CartLocators.QUANTITY_SELECT)
        try:
            if select.count():
                raw = (select.first.input_value() or "").strip()
                if raw.isdigit():
                    return int(raw)
        except Exception:
            pass
        labeled = item.locator(
            "[aria-label*='Quantity'], [aria-label*='quantity'], "
            "button[data-a-selector='increment']"
        )
        try:
            total = min(labeled.count(), 6)
        except Exception:
            total = 0
        for i in range(total):
            label = labeled.nth(i).get_attribute("aria-label") or ""
            found = re.search(r"(\d+)", label)
            if found and re.search(r"quantity", label, re.I):
                return int(found.group(1))
        return 0

    def _select_item_quantity(self, item, quantity: int) -> None:
        # Classic dropdown: native <select>, or the Qty prompt plus an Update button.
        select = item.locator(CartLocators.QUANTITY_SELECT)
        try:
            if select.count() and select.first.is_visible():
                select.first.select_option(str(quantity))
                self._click_quantity_update(item)
                return
        except Exception:
            pass
        prompt = item.locator(CartLocators.QUANTITY_VALUE).first
        try:
            if prompt.count() and prompt.is_visible():
                prompt.click()
        except Exception:
            dropdown = item.locator(".a-dropdown-container, span.a-button-dropdown").first
            expect(dropdown).to_be_visible()
            dropdown.click()
        option = self.page.locator(
            ".a-popover a, a.a-dropdown-link, li.a-dropdown-item a"
        ).filter(has_text=re.compile(rf"^\s*{quantity}\s*$"))
        expect(option.first).to_be_visible()
        option.first.click()
        self._click_quantity_update(item)

    def _click_quantity_update(self, item) -> None:
        update = item.get_by_role("button", name=re.compile(r"^Update$", re.I)).or_(
            item.locator("input[value='Update'], a[data-action='update']")
        )
        try:
            if update.count() and update.first.is_visible():
                update.first.click()
        except Exception:
            return

    def _expect_subtotal_item_count(self, expected: int) -> None:
        # Only assert when the active-cart subtotal label is on screen.
        label = self.subtotal_label
        visible = None
        try:
            total = min(label.count(), 6)
        except Exception:
            total = 0
        for i in range(total):
            node = label.nth(i)
            try:
                if node.is_visible():
                    visible = node
                    break
            except Exception:
                continue
        if visible is None:
            fallback = self.page.get_by_text(
                re.compile(rf"Subtotal\s*\(\s*{expected}\s+items?\s*\)", re.I)
            )
            try:
                if fallback.count() == 0 or not fallback.first.is_visible():
                    return
                visible = fallback.first
            except Exception:
                return
        text = " ".join((visible.inner_text() or visible.text_content() or "").split())
        noun = "item" if expected == 1 else "items"
        assert re.search(rf"\b{expected}\s+{noun}\b", text, re.I) or re.search(
            rf"\b{expected}\s+items?\b", text, re.I
        ), f"Subtotal label {text!r} does not show {expected} items"
