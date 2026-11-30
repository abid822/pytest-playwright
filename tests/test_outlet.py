import pytest

from pages.outlet_page import OutletPage


@pytest.mark.desktop_only
@pytest.mark.outlet
def test_outlet_kitchen_shows_a_price(outlet_page: OutletPage):
    """Opens Amazon Outlet, checks the store departments, and opens
    Kitchen to see a price.
    """
    # Step 1: Open the Amazon Outlet store
    outlet_page.open_outlet()
    # Step 2: Core store departments are listed
    outlet_page.expect_core_categories()
    # Step 3: Open Kitchen
    outlet_page.open_category("Kitchen")
    # Step 4: A product on that page shows a price
    outlet_page.expect_priced_product()
