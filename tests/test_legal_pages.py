import pytest

from pages.legal_page import LegalPage


@pytest.mark.desktop_only
@pytest.mark.legal
def test_footer_conditions_of_use_and_privacy_notice_open(legal_page: LegalPage):
    """Opens Conditions of Use and Privacy Notice from the home footer."""
    # Step 1: Open Amazon home
    legal_page.open_home()
    # Step 2: Scroll to the footer and click Conditions of Use
    legal_page.open_conditions_of_use()
    # Step 3: Help URL and Conditions of Use heading are showing
    legal_page.expect_conditions_of_use()
    # Step 4: Reopen home, scroll to the footer, and click Privacy Notice
    legal_page.open_home()
    legal_page.open_privacy_notice()
    # Step 5: Help URL and Privacy Notice heading are showing
    legal_page.expect_privacy_notice()
