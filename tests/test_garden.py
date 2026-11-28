import pytest

from pages.garden_page import GardenPage


@pytest.mark.desktop_only
@pytest.mark.garden
def test_garden_outdoor_storage_shows_a_price(garden_page: GardenPage):
    """Opens Patio, Lawn & Garden, checks the store categories, and opens
    Outdoor storage to see a price.
    """
    # Step 1: Open the Patio, Lawn & Garden store
    garden_page.open_garden()
    # Step 2: Core store categories are listed
    garden_page.expect_core_categories()
    # Step 3: Open Outdoor storage
    garden_page.open_category("Outdoor storage")
    # Step 4: A product on that page shows a price
    garden_page.expect_priced_product()
