import pytest

from pages.home_page import HomePage
from pages.product_page import ProductPage
from pages.search_results_page import SearchResultsPage

# A common household product. The first organic result has a standard detail page.
PRODUCT_QUERY = "aaa batteries"


@pytest.mark.desktop_only
@pytest.mark.product
@pytest.mark.cart
def test_add_to_cart_from_product_detail_page(
    search_results_page: SearchResultsPage,
    product_page: ProductPage,
    home_page: HomePage,
):
    """Searches for batteries, opens the first result, adds it from the detail page, and checks the cart."""
    # Step 1: Search for a product that has a detail page
    search_results_page.search_from_home(PRODUCT_QUERY)
    # Step 2: Open the first organic result
    product_page.open_first_result()
    # Step 3: Title and Add to cart are visible, then add the product
    product_page.expect_title_and_add_to_cart()
    product_page.add_to_cart()
    # Step 4: Added to Cart confirmation, and the header cart is no longer empty
    product_page.expect_added_to_cart()
    home_page.expect_cart_not_empty()
