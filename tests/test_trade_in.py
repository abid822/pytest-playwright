import pytest

from pages.trade_in_page import TradeInPage


@pytest.mark.desktop_only
@pytest.mark.trade_in
def test_trade_in_device_shows_a_price(trade_in_page: TradeInPage):
    """Opens Amazon Trade-In, checks the program steps, and checks that a device shows a price."""
    # Step 1: Open Amazon Trade-In
    trade_in_page.open_trade_in()
    # Step 2: Core program steps are listed
    trade_in_page.expect_core_steps()
    # Step 3: The shop row is on the page
    trade_in_page.expect_shop_section()
    # Step 4: A device in that row shows a price
    trade_in_page.expect_priced_product()
