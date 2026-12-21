import pytest

from pages.search_results_page import SearchResultsPage

# A common product search. The left nav offers a Brands refinement.
BRAND_QUERY = "wireless mouse"


@pytest.mark.desktop_only
@pytest.mark.search
def test_search_brand_filter_applies_and_clears(
    search_results_page: SearchResultsPage,
):
    """Searches for a wireless mouse, applies the first Brands filter, and clears it."""
    # Step 1: Search for a product that has brand filters
    search_results_page.search_from_home(BRAND_QUERY)
    # Step 2: Apply the first visible brand in the Brands refinement section
    search_results_page.filter_by_first_visible_brand()
    # Step 3: The brand filter is applied and product cards stay visible
    search_results_page.expect_brand_filter_applied()
    # Step 4: Clear the Brands filter
    search_results_page.clear_brand_filter()
    # Step 5: The brand refinement is gone and product cards stay visible
    search_results_page.expect_brand_filter_cleared()
