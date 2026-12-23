import pytest

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage


@pytest.mark.cart
def test_remove_item_from_cart_empties_cart(
    home_page: HomePage,
    search_results_page: SearchResultsPage,
    cart_page: CartPage,
):
    """Adds a USB-C cable, removes it on the cart page, and checks the cart is empty."""
    # Step 1: Open Amazon home
    home_page.open_home()
    # Step 2: Search for a USB-C charging cable
    home_page.search("usb c charging cable")
    # Step 3: Add the first result and confirm the cart badge is no longer 0
    search_results_page.add_first_result_to_cart()
    home_page.expect_cart_not_empty()
    # Step 4: Open the shopping cart from the header cart link
    cart_page.open_cart_from_header()
    # Step 5: Confirm an item is listed, then remove it
    cart_page.expect_has_items()
    cart_page.remove_first_item()
    # Step 6: The cart page is empty and the header badge is back to 0
    cart_page.expect_empty()
