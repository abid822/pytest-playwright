import pytest

from pages.prime_page import PrimePage


@pytest.mark.desktop_only
@pytest.mark.prime
def test_prime_monthly_plan_shows_a_price(prime_page: PrimePage):
    """Opens Amazon Prime, checks the core benefits, and checks that the monthly plan shows a price."""
    # Step 1: Open Amazon Prime
    prime_page.open_prime()
    # Step 2: Core benefits are listed
    prime_page.expect_core_benefits()
    # Step 3: Prime Monthly is one of the plans
    prime_page.expect_monthly_plan()
    # Step 4: The monthly plan shows a price
    prime_page.expect_monthly_price()
