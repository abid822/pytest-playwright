import re

from playwright.sync_api import Page, expect

from locators.amazon_music_locators import AmazonMusicLocators
from pages.base_page import BasePage

# Plans that stay in the Amazon Music subnav. Promo tiles rotate.
CORE_PLANS = [
    "Amazon Music Unlimited",
    "Amazon Music Prime",
    "Amazon Music Free",
]


class AmazonMusicPage(BasePage):
    """Amazon Music: streaming plans, then a priced Unlimited offer."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.subnav = page.locator(AmazonMusicLocators.SUBNAV)

    def _plan_link(self, name: str):
        # Link text includes surrounding whitespace. Match the subnav label.
        return self.page.locator(AmazonMusicLocators.SUBNAV_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        ).first

    def _offer_price(self):
        # The monthly price sits under the intro offer. Promo copy rotates.
        return self.page.locator(AmazonMusicLocators.OFFER_PRICE).filter(
            has_text=re.compile(r"\$\s*\d+(?:\.\d{2})?\s*/\s*mo", re.I)
        ).first

    def _music_ready(self) -> bool:
        # The document title says Amazon Music, and a plan link has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Amazon Music", title, re.I):
                return False
            link = self._plan_link(CORE_PLANS[0])
            return link.count() > 0 and link.is_visible()
        except Exception:
            return False

    def open_amazon_music(self) -> None:
        # Step 1: Open Amazon Music Unlimited.
        # The first response is sometimes a shell with no plan subnav.
        self.open(AmazonMusicLocators.URL)
        for _ in range(2):
            if self._music_ready():
                break
            # A reload paints the plans. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Amazon Music is showing, not a bot checkpoint.
        expect(self.page).to_have_url(
            re.compile(r"amazon\.com/music/unlimited", re.I)
        )
        self.expect_title(re.compile(r"Amazon Music", re.I))
        expect(self._plan_link(CORE_PLANS[0])).to_be_visible()

    def expect_core_plans(self, names: list[str] | None = None) -> None:
        # Step 1: The plan subnav is on screen
        expect(self.subnav).to_be_visible()
        # Step 2: Each core plan is listed
        missing = []
        for name in names or CORE_PLANS:
            link = self._plan_link(name)
            try:
                link.scroll_into_view_if_needed(timeout=3000)
                visible = link.count() > 0 and link.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Amazon Music plans: {missing}"

    def expect_unlimited_plan(self) -> None:
        # Unlimited stays in the subnav. The label is the plan name.
        link = self._plan_link("Amazon Music Unlimited")
        expect(link).to_be_visible()

    def expect_unlimited_price(self) -> None:
        # The Unlimited offer shows a monthly dollar price.
        price = self._offer_price()
        expect(price).to_be_visible()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Amazon Music Unlimited has no price: {text!r}"
        )
