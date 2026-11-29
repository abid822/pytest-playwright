import pytest

from pages.televisions_page import TelevisionsPage


@pytest.mark.desktop_only
@pytest.mark.televisions
def test_televisions_streaming_player_shows_a_price(
    televisions_page: TelevisionsPage,
):
    """Opens Televisions, checks the store categories, and opens
    Streaming Media Players to see a price.
    """
    # Step 1: Open the Televisions store
    televisions_page.open_televisions()
    # Step 2: Core store categories are listed
    televisions_page.expect_core_categories()
    # Step 3: Open Streaming Media Players
    televisions_page.open_category("Streaming Media Players")
    # Step 4: A product on that page shows a price
    televisions_page.expect_priced_product()
