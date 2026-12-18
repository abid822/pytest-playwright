import pytest

from pages.movers_and_shakers_page import MoversAndShakersPage


@pytest.mark.desktop_only
@pytest.mark.movers_and_shakers
def test_movers_and_shakers_department_navigation(
    movers_and_shakers_page: MoversAndShakersPage,
):
    """Opens Movers & Shakers, checks the department column, and opens Electronics."""
    # Step 1: Open the Movers & Shakers page
    movers_and_shakers_page.open_movers_and_shakers()
    # Step 2: The department column is listed
    movers_and_shakers_page.expect_core_departments()
    # Step 3: Open Electronics
    movers_and_shakers_page.open_department("Electronics")
    # Step 4: A product link, or the empty-category notice
    movers_and_shakers_page.expect_product_link()
