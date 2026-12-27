import pytest

from pages.amazon_basics_page import AmazonBasicsPage


@pytest.mark.desktop_only
@pytest.mark.amazon_basics
def test_amazon_basics_store_page_loads(amazon_basics_page: AmazonBasicsPage):
    """Opens the Amazon Basics brand store and checks that the page has loaded."""
    # Step 1: Open the Amazon Basics brand store
    amazon_basics_page.open_amazon_basics()
    # Step 2: The store URL, title, brand mark, and nav or a product tile are showing
    amazon_basics_page.expect_amazon_basics_store()
