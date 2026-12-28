import re

from playwright.sync_api import Page, expect

from locators.kindle_unlimited_locators import KindleUnlimitedLocators
from pages.base_page import BasePage

KU_URL = re.compile(r"/kindle-dbs/.*ku|kindle-unlimited", re.I)
KU_NAME = re.compile(r"Kindle\s*Unlimited", re.I)
# Classic title says Kindle Unlimited. The current landing title says Kindle+.
PAGE_NAME = re.compile(r"Kindle\s*Unlimited|Kindle\+", re.I)
CTA_NAME = re.compile(r"try|free|join|sign\s*up|get\s*started|\bstart\b", re.I)
START_HERE = re.compile(r"^Start here\.?$", re.I)


class KindleUnlimitedPage(BasePage):
    """Amazon Kindle Unlimited: the landing page loads."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading_block = page.locator(KindleUnlimitedLocators.HEADING_BLOCK)

    def _ku_label(self):
        # A heading, or the hero line. The label says Kindle Unlimited.
        heading = self.page.get_by_role("heading", name=KU_NAME)
        hero = self.heading_block.get_by_text(KU_NAME)
        return heading.or_(hero)

    def _kindle_plus_heading(self):
        # The rebranded landing uses Kindle+ in a heading.
        return self.page.get_by_role("heading", name=re.compile(r"Kindle\+", re.I))

    def _cta(self):
        # Sign-up / free-trial control. "Start here." is the account menu.
        button = self.page.get_by_role("button", name=CTA_NAME)
        hero = self.page.locator(KindleUnlimitedLocators.CTA_BUTTON)
        link = self.page.get_by_role("link", name=CTA_NAME).filter(
            has_not_text=START_HERE
        )
        return button.or_(hero).or_(link)

    def _on_ku_url(self) -> bool:
        return KU_URL.search(self.page.url or "") is not None

    def _on_sign_in(self) -> bool:
        url = (self.page.url or "").lower()
        return "/ap/signin" in url or "/ap/register" in url

    def _has_ku_identity(self) -> bool:
        title = self.page.title() or ""
        if KU_NAME.search(title):
            return True
        try:
            label = self._ku_label().locator("visible=true")
            if label.count() > 0 and label.first.is_visible():
                return True
            heading = self._kindle_plus_heading().locator("visible=true")
            return heading.count() > 0 and heading.first.is_visible()
        except Exception:
            return False

    def _visible_cta(self):
        cta = self._cta().locator("visible=true")
        return cta

    def _cta_visible(self) -> bool:
        try:
            cta = self._visible_cta()
            count = cta.count()
            for i in range(min(count, 8)):
                item = cta.nth(i)
                text = " ".join((item.inner_text() or "").split())
                if START_HERE.search(text):
                    continue
                if item.is_visible():
                    return True
            return False
        except Exception:
            return False

    def _ku_ready(self) -> bool:
        # The first response can keep the KU path with a blank title.
        # A sign-in redirect is not the landing page.
        try:
            if self._on_sign_in() or not self._on_ku_url():
                return False
            if not self._has_ku_identity():
                return False
            return self._cta_visible()
        except Exception:
            return False

    def _open_landing_again(self) -> None:
        # Continue shopping can send the browser back to the home page.
        # A blank title on the KU URL needs a reload to paint.
        if self._on_ku_url() and not (self.page.title() or "").strip():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(
                KindleUnlimitedLocators.URL, wait_until="domcontentloaded"
            )
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if not self._on_ku_url() and not self._on_sign_in():
            self.page.goto(
                KindleUnlimitedLocators.URL, wait_until="domcontentloaded"
            )
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        if self._on_ku_url() and not (self.page.title() or "").strip():
            try:
                self.page.wait_for_function(
                    "() => /kindle/i.test((document.title || '').trim())",
                    timeout=8000,
                )
            except Exception:
                self.page.reload(wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()

    def open_kindle_unlimited(self) -> None:
        # Step 1: Open the Kindle Unlimited landing page.
        # The first response is sometimes a shell with no heading.
        self.open(KindleUnlimitedLocators.URL)
        for _ in range(3):
            if self._ku_ready():
                break
            self._open_landing_again()
        self.expect_kindle_unlimited()

    def expect_kindle_unlimited(self) -> None:
        # Step 2: The Kindle Unlimited landing is showing, not a bot checkpoint
        # or a sign-in page.
        expect(self.page).to_have_url(KU_URL)
        title = self.page.title() or ""
        if title.strip():
            assert PAGE_NAME.search(title) or KU_NAME.search(title), (
                f"Unexpected title: {title!r}"
            )
        label = self._ku_label().locator("visible=true")
        heading = self._kindle_plus_heading().locator("visible=true")
        expect(label.or_(heading).locator("visible=true").first).to_be_visible()
        cta = self._visible_cta()
        expect(cta.first).to_be_visible()
        text = " ".join((cta.first.inner_text() or "").split())
        assert not START_HERE.search(text), (
            f"Sign-up control was the account menu: {text!r}"
        )
