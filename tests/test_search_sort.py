import pytest

from pages.search_results_page import SearchResultsPage

# A common accessory search. The results page offers Price: Low to High.
SORT_QUERY = "usb c cable"


@pytest.mark.desktop_only
@pytest.mark.search
def test_search_sort_price_low_to_high(
    search_results_page: SearchResultsPage,
):
    """Searches for a USB-C cable, sorts Price: Low to High, and checks that sort stays selected."""
    # Step 1: Open Amazon home and search for a USB-C cable
    search_results_page.search_from_home(SORT_QUERY)
    # Step 2: Choose Price: Low to High in Sort by
    search_results_page.sort_by_price_low_to_high()
    # Step 3: The sort stays in the URL and on the dropdown, with results listed
    search_results_page.expect_sorted_by_price_low_to_high()
