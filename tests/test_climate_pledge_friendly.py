import pytest

from pages.climate_pledge_friendly_page import ClimatePledgeFriendlyPage


@pytest.mark.desktop_only
@pytest.mark.climate_pledge
def test_climate_pledge_friendly_store_and_category(
    climate_pledge_friendly_page: ClimatePledgeFriendlyPage,
):
    """Opens the Climate Pledge Friendly store, checks the store name
    and a shopping category, and opens Sustainability Features.
    """
    # Step 1: Open the Climate Pledge Friendly store
    climate_pledge_friendly_page.open_climate_pledge_friendly()
    # Step 2: A heading or title names Climate Pledge Friendly
    climate_pledge_friendly_page.expect_store_name()
    # Step 3: A shopping category is visible
    climate_pledge_friendly_page.expect_shopping_category()
    # Step 4: Open Sustainability Features and check the category page loaded
    climate_pledge_friendly_page.open_category()
