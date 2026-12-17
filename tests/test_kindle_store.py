import pytest

from pages.kindle_store_page import KindleStorePage


@pytest.mark.desktop_only
@pytest.mark.kindle_store
def test_kindle_ebooks_store_page_loads(kindle_store_page: KindleStorePage):
    """Opens the Kindle eBooks store and checks that the page has loaded."""
    # Step 1: Open the Kindle eBooks store
    kindle_store_page.open_kindle_store()
    # Step 2: The store URL, title, and a Kindle label are showing
    kindle_store_page.expect_kindle_store()
