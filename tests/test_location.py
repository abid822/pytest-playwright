import pytest

from pages.location_page import LocationPage


@pytest.mark.desktop_only
@pytest.mark.location
def test_deliver_to_offers_a_zip_code_and_other_countries(
    location_page: LocationPage,
):
    """Opens Deliver to, checks the ZIP field and ship-outside countries, and leaves the location unchanged."""
    # Step 1: Open the Deliver to chooser from the header
    location_page.open_location_chooser()
    # Step 2: A ZIP code can be entered, and Canada, the UK, Japan, and Mexico are offered
    location_page.expect_zip_and_ship_countries()
