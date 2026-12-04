import pytest

from pages.amazon_kids_page import AmazonKidsPage


@pytest.mark.desktop_only
@pytest.mark.amazon_kids
def test_amazon_kids_device_shows_a_price(amazon_kids_page: AmazonKidsPage):
    """Opens Amazon Kids, checks the age groups, and checks that a device shows a price."""
    # Step 1: Open Amazon Kids
    amazon_kids_page.open_amazon_kids()
    # Step 2: Core device features are listed
    amazon_kids_page.expect_core_features()
    # Step 3: Age groups are on the page
    amazon_kids_page.expect_age_groups()
    # Step 4: A kids device shows a price
    amazon_kids_page.expect_priced_product()
