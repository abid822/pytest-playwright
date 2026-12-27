import pytest

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage


@pytest.mark.cart
def test_save_cart_item_for_later(
    home_page: HomePage,
    search_results_page: SearchResultsPage,
    cart_page: CartPage,
):
    """Adds a USB-C cable, saves it for later, and checks Saved for later."""
    # Step 1: Open Amazon home
    home_page.open_home()
    # Step 2: Search for a USB-C charging cable
    home_page.search("usb c charging cable")
    # Step 3: Add the first result and confirm the cart badge is no longer 0
    search_results_page.add_first_result_to_cart()
    home_page.expect_cart_not_empty()
    # Step 4: Open the shopping cart from the header cart link
    cart_page.open_cart_from_header()
    # Step 5: Confirm an item is listed, then save the first item for later
    cart_page.expect_has_items()
    cart_page.save_first_item_for_later()
    # Step 6: Active cart is empty, badge is 0, and Saved for later lists the item
    cart_page.expect_saved_for_later()
