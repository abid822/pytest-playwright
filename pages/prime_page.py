import re

from playwright.sync_api import Page, expect

from locators.prime_locators import PrimeLocators
from pages.base_page import BasePage

# Benefits that stay on the Prime page. Promo tiles rotate.
CORE_BENEFITS = [
    "Fast, free delivery",
    "Unlimited streaming",
    "Amazon Music with Prime",
]


class PrimePage(BasePage):
    """Amazon Prime: membership benefits, then a priced monthly plan."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _benefit_heading(self, name: str):
        return self.page.get_by_role(
            "heading", name=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )

    def _plan_option(self, name: str):
        # The radio's accessible text starts with the plan name.
        return self.page.locator(PrimeLocators.PLAN_OPTION).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\b", re.I)
        ).first

    def _prime_ready(self) -> bool:
        # The document title says Prime, and the monthly plan has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Prime", title, re.I):
                return False
            plan = self._plan_option("Prime Monthly")
            return plan.count() > 0 and plan.is_visible()
        except Exception:
            return False

    def open_prime(self) -> None:
        # Step 1: Open Amazon Prime.
        # The first response is sometimes a shell with no plan chooser.
        self.open(PrimeLocators.URL)
        for _ in range(2):
            if self._prime_ready():
                break
            # A reload paints the plans. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Amazon Prime is showing, not a bot checkpoint.
        expect(self.page).to_have_url(
            re.compile(r"amazon\.com/(?:amazonprime|prime)(?:[/?#]|$)", re.I)
        )
        self.expect_title(re.compile(r"Prime", re.I))
        expect(self._plan_option("Prime Monthly")).to_be_visible()

    def expect_core_benefits(self, names: list[str] | None = None) -> None:
        # Step 1: A core benefit heading is on screen
        expect(self._benefit_heading(CORE_BENEFITS[0])).to_be_visible()
        # Step 2: Each core benefit is listed
        missing = []
        for name in names or CORE_BENEFITS:
            heading = self._benefit_heading(name)
            try:
                heading.first.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.first.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Prime benefits: {missing}"

    def expect_monthly_plan(self) -> None:
        # Prime Monthly stays in the plan chooser. The label is the plan name.
        plan = self._plan_option("Prime Monthly")
        plan.scroll_into_view_if_needed()
        expect(plan).to_be_visible()

    def expect_monthly_price(self) -> None:
        # The monthly plan shows a dollar price.
        plan = self._plan_option("Prime Monthly")
        expect(plan).to_be_visible()
        text = " ".join((plan.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Prime Monthly has no price: {text!r}"
        )
