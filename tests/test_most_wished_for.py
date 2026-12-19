import pytest

from pages.most_wished_for_page import MostWishedForPage


@pytest.mark.desktop_only
@pytest.mark.most_wished_for
def test_most_wished_for_department_navigation(
    most_wished_for_page: MostWishedForPage,
):
    """Opens Most Wished For, checks the department column, and opens Books."""
    # Step 1: Open the Most Wished For page
    most_wished_for_page.open_most_wished_for()
    # Step 2: The department column is listed
    most_wished_for_page.expect_core_departments()
    # Step 3: Open Books
    most_wished_for_page.open_department("Books")
    # Step 4: A product link, or the empty-category notice
    most_wished_for_page.expect_product_link()
