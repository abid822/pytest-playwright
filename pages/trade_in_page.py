import re

from playwright.sync_api import Page, expect

from locators.trade_in_locators import TradeInLocators
from pages.base_page import BasePage

# Steps that stay on the Trade-In page. The shop row below them rotates.
CORE_STEPS = [
    "Tell us about your trade-in device",
    "Buy a new device with your discount",
    "Send or drop-off your trade-in",
    "Get your device's trade-in value",
]


class TradeInPage(BasePage):
    """Amazon Trade-In: program steps, then a priced device."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _heading(self, name: str):
        # Heading text includes surrounding whitespace. Match the step label.
        return self.page.get_by_role(
            "heading", name=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def _trade_in_ready(self) -> bool:
        # The document title says Amazon Trade-In, and the steps have painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Amazon Trade-In", title, re.I):
                return False
            heading = self._heading("How the Trade-in program works")
            return heading.count() > 0 and heading.is_visible()
        except Exception:
            return False

    def open_trade_in(self) -> None:
        # Step 1: Open Amazon Trade-In.
        # The first response is sometimes a shell with no program steps.
        self.open(TradeInLocators.URL)
        for _ in range(2):
            if self._trade_in_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Amazon Trade-In is showing, not a bot checkpoint.
        expect(self.page).to_have_url(re.compile(r"node=9187220011(?:&|$)"))
        self.expect_title(re.compile(r"Amazon Trade-In", re.I))
        expect(self._heading("How the Trade-in program works")).to_be_visible()

    def expect_core_steps(self, names: list[str] | None = None) -> None:
        # Step 1: Each program step is listed
        missing = []
        for name in names or CORE_STEPS:
            heading = self._heading(name)
            try:
                heading.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Amazon Trade-In steps: {missing}"

    def expect_shop_section(self) -> None:
        # The shop row stays under the program steps. The devices in it rotate.
        heading = self._heading("Shop now and save with Trade-in")
        heading.scroll_into_view_if_needed()
        expect(heading).to_be_visible()

    def expect_priced_product(self) -> None:
        # A device in the shop row shows a dollar price.
        price = self.page.locator(TradeInLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Trade-In product has no price: {text!r}"
        )
