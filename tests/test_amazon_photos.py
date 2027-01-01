import pytest

from pages.amazon_photos_page import AmazonPhotosPage


@pytest.mark.desktop_only
@pytest.mark.amazon_photos
def test_amazon_photos_landing_page(amazon_photos_page: AmazonPhotosPage):
    """Opens the Amazon Photos landing page and checks the name and a call to action."""
    # Step 1: Open the Amazon Photos landing page
    amazon_photos_page.open_amazon_photos()
    # Step 2: The URL is on amazon.com and points to the Photos page
    amazon_photos_page.expect_photos_url()
    # Step 3: A heading or page title names Amazon Photos
    amazon_photos_page.expect_photos_name()
    # Step 4: A call to action is visible
    amazon_photos_page.expect_cta()
