import pytest

from pages.most_gifted_page import MostGiftedPage


@pytest.mark.desktop_only
@pytest.mark.most_gifted
def test_most_gifted_department_navigation(
    most_gifted_page: MostGiftedPage,
):
    """Opens Most Gifted, checks the department column, and opens Books."""
    # Step 1: Open the Most Gifted page
    most_gifted_page.open_most_gifted()
    # Step 2: The department column is listed
    most_gifted_page.expect_core_departments()
    # Step 3: Open Books
    most_gifted_page.open_department("Books")
    # Step 4: A product link, or the empty-category notice
    most_gifted_page.expect_product_link()
