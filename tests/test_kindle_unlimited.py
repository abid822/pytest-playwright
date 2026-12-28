import pytest

from pages.kindle_unlimited_page import KindleUnlimitedPage


@pytest.mark.desktop_only
@pytest.mark.kindle_unlimited
def test_kindle_unlimited_landing_page_loads(
    kindle_unlimited_page: KindleUnlimitedPage,
):
    """Opens the Kindle Unlimited landing page and checks that the page has loaded."""
    # Step 1: Open the Kindle Unlimited landing page
    kindle_unlimited_page.open_kindle_unlimited()
    # Step 2: The landing URL, Kindle Unlimited name, and a sign-up control are showing
    kindle_unlimited_page.expect_kindle_unlimited()
