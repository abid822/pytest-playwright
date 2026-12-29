import pytest

from pages.coupons_page import CouponsPage


@pytest.mark.desktop_only
@pytest.mark.coupons
def test_coupons_page_loads(coupons_page: CouponsPage):
    """Opens the Amazon Coupons page and checks that the page has loaded."""
    # Step 1: Open the Amazon Coupons page
    coupons_page.open_coupons()
    # Step 2: The coupons URL, Coupons name, and a filter or coupon card are showing
    coupons_page.expect_coupons()
