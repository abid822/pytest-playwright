import pytest

from pages.luxury_page import LuxuryPage


@pytest.mark.desktop_only
@pytest.mark.luxury
def test_luxury_store_shows_a_price(luxury_page: LuxuryPage):
    """Opens Luxury Stores, checks the store categories, and checks that a product shows a price."""
    # Step 1: Open Luxury Stores
    luxury_page.open_luxury()
    # Step 2: Core store categories are listed
    luxury_page.expect_core_categories()
    # Step 3: Women is one of those categories
    luxury_page.expect_women_category()
    # Step 4: A product on the Luxury Stores page shows a price
    luxury_page.expect_priced_product()
