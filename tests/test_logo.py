import pytest

from pages.logo_page import LogoPage


@pytest.mark.logo
def test_logo_returns_to_home(logo_page: LogoPage):
    """Opens a page that is not home, clicks the header logo, and checks the home search box."""
    # Step 1: Open a public page that is not home
    logo_page.open_away_from_home()
    # Step 2: The header logo returns to home
    logo_page.click_logo_and_expect_home()
