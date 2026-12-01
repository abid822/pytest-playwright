import pytest

from pages.subscribe_save_page import SubscribeSavePage


@pytest.mark.desktop_only
@pytest.mark.subscribe_save
def test_subscribe_save_grocery_shows_a_price(subscribe_save_page: SubscribeSavePage):
    """Opens Subscribe & Save, checks the store categories, and opens
    Grocery to see a price.
    """
    # Step 1: Open the Subscribe & Save store
    subscribe_save_page.open_subscribe_save()
    # Step 2: Core store categories are listed
    subscribe_save_page.expect_core_categories()
    # Step 3: Open Grocery
    subscribe_save_page.open_category("Grocery")
    # Step 4: A product on that page shows a price
    subscribe_save_page.expect_priced_product()
