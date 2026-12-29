import re

from playwright.sync_api import Page, expect

from locators.coupons_locators import CouponsLocators
from pages.base_page import BasePage

# /coupons stays on that path, or Amazon opens the Coupons collection
# on Today's Deals or a seasonal event.
COUPONS_URL = re.compile(
    r"/coupons|bubble-id=[^&#]*coupons|/gp/coupon",
    re.I,
)
COUPONS_NAME = re.compile(r"Coupons?", re.I)
SIGNIN_PATH = re.compile(r"/(?:ap/signin|gp/sign-in|ap/register)(?:/|$)", re.I)


class CouponsPage(BasePage):
    """Amazon Coupons: the coupons page loads."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.coupons_filter = page.locator(CouponsLocators.COUPONS_FILTER)
        self.coupon_card = page.locator(CouponsLocators.COUPON_CARD)
        self.category_filter = page.locator(CouponsLocators.CATEGORY_FILTER)

    def _coupons_label(self):
        # A heading, or the Coupons filter. The current deals layout
        # titles the page Today's Deals and names the filter Coupons.
        heading = self.page.get_by_role("heading", name=COUPONS_NAME)
        text = self.page.locator("h1, h2, h3, span").filter(has_text=COUPONS_NAME)
        named_filter = self.page.get_by_role(
            "button", name=re.compile(r"^Coupons$", re.I)
        )
        return heading.or_(text).or_(named_filter).or_(self.coupons_filter)

    def _coupon_controls(self):
        # A Coupons filter, another category bubble, or a coupon card.
        return self.coupons_filter.or_(self.category_filter).or_(self.coupon_card)

    def _on_coupons_url(self) -> bool:
        return COUPONS_URL.search(self.page.url or "") is not None

    def _on_sign_in(self) -> bool:
        url = (self.page.url or "").lower()
        return SIGNIN_PATH.search(url) is not None

    def _has_coupons_identity(self) -> bool:
        title = self.page.title() or ""
        if COUPONS_NAME.search(title):
            return True
        try:
            label = self._coupons_label().locator("visible=true")
            return label.count() > 0 and label.first.is_visible()
        except Exception:
            return False

    def _controls_visible(self) -> bool:
        try:
            controls = self._coupon_controls().locator("visible=true")
            return controls.count() > 0 and controls.first.is_visible()
        except Exception:
            return False

    def _coupons_ready(self) -> bool:
        # The first response can keep a coupons URL with a blank title.
        # A sign-in redirect is not the coupons page.
        try:
            if self._on_sign_in() or not self._on_coupons_url():
                return False
            if not self._has_coupons_identity():
                return False
            return self._controls_visible()
        except Exception:
            return False

    def _open_coupons_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the coupons URL needs a reload to paint.
        if self._on_coupons_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(CouponsLocators.URL, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_coupons_url() and not self._on_sign_in():
            self.page.goto(CouponsLocators.URL, wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        if self._on_coupons_url() and not (self.page.title() or "").strip():
            try:
                self.page.wait_for_function(
                    "() => (document.title || '').trim().length > 0",
                    timeout=8000,
                )
            except Exception:
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()

    def open_coupons(self) -> None:
        # Step 1: Open the Amazon Coupons page.
        # The first response is sometimes a shell, or a redirect to the
        # Coupons collection on Today's Deals or a seasonal event.
        self.open(CouponsLocators.URL)
        for _ in range(3):
            if self._coupons_ready():
                break
            self._open_coupons_again()
        self.expect_coupons()

    def expect_coupons(self) -> None:
        # Step 2: The Coupons page is showing, not a bot checkpoint
        # or a sign-in page.
        expect(self.page).to_have_url(COUPONS_URL)
        title = self.page.title() or ""
        if title.strip():
            # Classic title says Coupons. The deals redirect says Deals.
            assert re.search(r"Coupons?|Deals", title, re.I), (
                f"Unexpected title: {title!r}"
            )
        expect(self._coupons_label().locator("visible=true").first).to_be_visible()
        expect(
            self._coupon_controls().locator("visible=true").first
        ).to_be_visible()
