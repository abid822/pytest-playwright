import pytest

from pages.search_results_page import SearchResultsPage

# A common product search with several sort orders.
SORT_QUERY = "usb flash drive"


@pytest.mark.desktop_only
@pytest.mark.search
def test_search_sort_updates_selected_option_and_url(
    search_results_page: SearchResultsPage,
):
    """Searches for a USB flash drive and checks Avg. Customer Review, then Newest Arrivals."""
    # Step 1: Search for a product that has the standard sort options
    search_results_page.search_from_home(SORT_QUERY)
    # Step 2: Sort by Avg. Customer Review
    search_results_page.sort_by_option("Avg. Customer Review", "review-rank")
    # Step 3: The URL, the Sort by control, and the product cards stay on that sort
    search_results_page.expect_sort_selected("Avg. Customer Review", "review-rank")
    # Step 4: Change the sort to Newest Arrivals
    search_results_page.sort_by_option("Newest Arrivals", "date-desc-rank")
    # Step 5: The URL, the Sort by control, and the product cards stay on that sort
    search_results_page.expect_sort_selected("Newest Arrivals", "date-desc-rank")
