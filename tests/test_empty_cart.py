import pytest

from pages.cart_page import CartPage


@pytest.mark.cart
def test_header_cart_opens_an_empty_cart(cart_page: CartPage):
    """Opens the header cart on a fresh session and checks that the cart is empty."""
    # Step 1: Open the cart from the header
    cart_page.open_from_header()
    # Step 2: The badge is 0 and the cart page lists no items
    cart_page.expect_empty()
