import pytest

from pages.amazon_second_chance_page import AmazonSecondChancePage


@pytest.mark.desktop_only
@pytest.mark.amazon_second_chance
def test_amazon_second_chance_page(amazon_second_chance_page: AmazonSecondChancePage):
    """Opens the Amazon Second Chance page and checks the name and a core program link."""
    # Step 1: Open the Amazon Second Chance page
    amazon_second_chance_page.open_amazon_second_chance()
    # Step 2: The URL is on amazon.com and points to the Second Chance page
    amazon_second_chance_page.expect_second_chance_url()
    # Step 3: A heading, the page title, or a visible store name says Second Chance
    amazon_second_chance_page.expect_second_chance_name()
    # Step 4: A visible link points to Trade-In, Amazon Renewed, or Amazon Resale
    amazon_second_chance_page.expect_core_program_link()
