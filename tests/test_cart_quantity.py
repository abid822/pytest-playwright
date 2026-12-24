import pytest

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage


@pytest.mark.cart
def test_increment_cart_item_quantity_updates_count(
    home_page: HomePage,
    search_results_page: SearchResultsPage,
    cart_page: CartPage,
):
    """Adds a USB-C cable, raises its cart quantity by 1, and checks the badge and line quantity."""
    # Step 1: Open Amazon home
    home_page.open_home()
    # Step 2: Search for a USB-C charging cable
    home_page.search("usb c charging cable")
    # Step 3: Add the first result and confirm the cart badge is no longer 0
    search_results_page.add_first_result_to_cart()
    home_page.expect_cart_not_empty()
    # Step 4: Open the shopping cart from the header cart link
    cart_page.open_cart_from_header()
    # Step 5: Confirm an item is listed, read the badge, and increment quantity by 1
    cart_page.expect_has_items()
    previous = cart_page.cart_badge_count()
    cart_page.increment_first_item_quantity()
    # Step 6: Badge, line quantity, and subtotal (when shown) reflect the new count
    cart_page.expect_quantity_increased(previous)
