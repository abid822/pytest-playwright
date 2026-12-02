import pytest

from pages.amazon_music_page import AmazonMusicPage


@pytest.mark.desktop_only
@pytest.mark.amazon_music
def test_amazon_music_unlimited_shows_a_price(amazon_music_page: AmazonMusicPage):
    """Opens Amazon Music, checks the streaming plans, and checks that Unlimited shows a price."""
    # Step 1: Open Amazon Music
    amazon_music_page.open_amazon_music()
    # Step 2: Core streaming plans are listed
    amazon_music_page.expect_core_plans()
    # Step 3: Unlimited is one of those plans
    amazon_music_page.expect_unlimited_plan()
    # Step 4: The Unlimited offer shows a price
    amazon_music_page.expect_unlimited_price()
