import re

from playwright.sync_api import Page, expect

from locators.amazon_photos_locators import AmazonPhotosLocators
from pages.base_page import BasePage

# /photos redirects to /photos/home, then to the Amazon Photos browse node.
PHOTOS_URL = re.compile(
    r"amazon\.com/(?:photos(?:/|$|\?)|b[/?].*node=13234696011)",
    re.I,
)
PHOTOS_NAME = re.compile(r"Amazon\s+Photos", re.I)
CTA_NAME = re.compile(
    r"^\s*(?:Sign in|Get started|Learn more|Download(?: the app)?)\s*$",
    re.I,
)
SIGNIN_PATH = re.compile(r"/(?:ap/signin|gp/sign-in|ap/register)(?:/|$)", re.I)


class AmazonPhotosPage(BasePage):
    """Amazon Photos: landing URL, name, and a call to action."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _photos_name(self):
        # A heading, the store logo, the header department label, or the title.
        # The live landing titles the hero around unlimited photo storage.
        heading = self.page.get_by_role("heading", name=PHOTOS_NAME)
        logo = self.page.locator(AmazonPhotosLocators.STORE_LOGO)
        search = self.page.locator(AmazonPhotosLocators.SEARCH_LABEL).filter(
            has_text=PHOTOS_NAME
        )
        named = self.page.get_by_text(PHOTOS_NAME)
        return heading.or_(logo).or_(search).or_(named)

    def _cta(self):
        # Get started and the Photos Sign in stay on the Photos strip.
        by_role = self.page.get_by_role("link", name=CTA_NAME)
        photos_cta = self.page.locator(AmazonPhotosLocators.PHOTOS_CTA)
        button = self.page.get_by_role("button", name=CTA_NAME)
        return by_role.or_(photos_cta).or_(button)

    def _on_photos_url(self) -> bool:
        url = self.page.url or ""
        return "amazon.com" in url.lower() and PHOTOS_URL.search(url) is not None

    def _on_sign_in(self) -> bool:
        url = (self.page.url or "").lower()
        return SIGNIN_PATH.search(url) is not None

    def _has_photos_name(self) -> bool:
        title = self.page.title() or ""
        if PHOTOS_NAME.search(title):
            return True
        try:
            name = self._photos_name().locator("visible=true")
            return name.count() > 0 and name.first.is_visible()
        except Exception:
            return False

    def _cta_visible(self) -> bool:
        try:
            cta = self._cta().locator("visible=true")
            return cta.count() > 0 and cta.first.is_visible()
        except Exception:
            return False

    def _photos_ready(self) -> bool:
        # The first response is sometimes a shell with no Photos mark.
        # A sign-in redirect is not the landing page.
        try:
            if self._on_sign_in() or not self._on_photos_url():
                return False
            if not self._has_photos_name():
                return False
            return self._cta_visible()
        except Exception:
            return False

    def _open_photos_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the Photos URL needs a reload to paint.
        if self._on_photos_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(
                AmazonPhotosLocators.URL, wait_until="domcontentloaded"
            )
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_photos_url() and not self._on_sign_in():
            self.page.goto(
                AmazonPhotosLocators.URL, wait_until="domcontentloaded"
            )
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        if self._on_photos_url() and not (self.page.title() or "").strip():
            try:
                self.page.wait_for_function(
                    "() => /amazon photos/i.test((document.title || '').trim())",
                    timeout=8000,
                )
            except Exception:
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()

    def open_amazon_photos(self) -> None:
        # Step 1: Open the Amazon Photos landing page.
        # Amazon redirects /photos to the Photos browse node when signed out.
        # The first response is sometimes a shell with no Photos mark.
        self.open(AmazonPhotosLocators.URL)
        for _ in range(3):
            if self._photos_ready():
                break
            self._open_photos_again()

    def expect_photos_url(self) -> None:
        # The URL stays on amazon.com and points at Photos or the browse node.
        expect(self.page).to_have_url(re.compile(r"amazon\.com", re.I))
        expect(self.page).to_have_url(PHOTOS_URL)

    def expect_photos_name(self) -> None:
        # A visible heading, logo, department label, or the page title names
        # Amazon Photos.
        title = self.page.title() or ""
        if PHOTOS_NAME.search(title):
            name = self._photos_name().locator("visible=true")
            if name.count() > 0 and name.first.is_visible():
                expect(name.first).to_be_visible()
            return
        expect(self._photos_name().locator("visible=true").first).to_be_visible()

    def expect_cta(self) -> None:
        # Sign in, Get started, Learn more, or Download is on screen.
        expect(self._cta().locator("visible=true").first).to_be_visible()
