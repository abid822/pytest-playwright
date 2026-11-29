import pytest

from pages.health_household_page import HealthHouseholdPage


@pytest.mark.desktop_only
@pytest.mark.health_household
def test_health_household_laundry_shows_a_price(
    health_household_page: HealthHouseholdPage,
):
    """Opens Health & Household, checks the store aisles, and opens
    Laundry to see a price.
    """
    # Step 1: Open the Health & Household store
    health_household_page.open_health_household()
    # Step 2: Core store aisles are listed
    health_household_page.expect_core_aisles()
    # Step 3: Open Laundry
    health_household_page.open_aisle("Laundry")
    # Step 4: A product on that page shows a price
    health_household_page.expect_priced_product()
