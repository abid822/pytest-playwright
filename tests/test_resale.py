import pytest

from pages.resale_page import ResalePage


@pytest.mark.desktop_only
@pytest.mark.resale
def test_amazon_resale_open_box_shows_a_price(resale_page: ResalePage):
    """Opens Amazon Resale, checks the open-box sections, and checks that a product shows a price."""
    # Step 1: Open Amazon Resale
    resale_page.open_resale()
    # Step 2: Core open-box sections are listed
    resale_page.expect_core_sections()
    # Step 3: Electronics is one of those sections
    resale_page.expect_electronics_section()
    # Step 4: The page still explains the old Warehouse Deals name
    resale_page.expect_warehouse_deals_note()
    # Step 5: An open-box product shows a price
    resale_page.expect_priced_product()
