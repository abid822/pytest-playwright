import pytest


@pytest.mark.desktop_only
@pytest.mark.smoke
@pytest.mark.tabs
def test_nav_tabs(home_page):
    # Step 1: Open Amazon home
    home_page.open_home()
    # Step 2: Core tabs are present. The deals tab may say Today's Deals
    # or the current seasonal event (Cyber Monday, Black Friday, Prime Day).
    home_page.expect_core_tabs()
