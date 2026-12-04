import re

from playwright.sync_api import Page, expect

from locators.alexa_skills_locators import AlexaSkillsLocators
from pages.base_page import BasePage

# Section headings that stay on the Alexa Skills shop. The cards under them rotate.
CORE_SECTIONS = [
    "Top Alexa Skills",
    "Top Games Skills",
    "Top Audio Skills",
]


def _label_pattern(name: str) -> re.Pattern:
    return re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)


class AlexaSkillsPage(BasePage):
    """Alexa Skills: shop sections, then a priced skill."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _heading(self, name: str):
        return self.page.get_by_role("heading", name=_label_pattern(name)).first

    def _skills_ready(self) -> bool:
        # The document title says Alexa Skills, and the how-to heading has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Alexa Skills", title, re.I):
                return False
            heading = self._heading("How to use Alexa Skills")
            return heading.count() > 0 and heading.is_visible()
        except Exception:
            return False

    def open_alexa_skills(self) -> None:
        # Step 1: Open the Alexa Skills shop.
        # The first response is sometimes a shell with no skill cards.
        self.open(AlexaSkillsLocators.URL)
        for _ in range(2):
            if self._skills_ready():
                break
            # A reload paints the shop. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Alexa Skills is showing, not a bot checkpoint.
        expect(self.page).to_have_url(
            re.compile(r"alexa-skills|node=13727921011")
        )
        self.expect_title(re.compile(r"Alexa Skills", re.I))
        expect(self._heading("How to use Alexa Skills")).to_be_visible()

    def expect_how_to(self) -> None:
        # The how-to heading stays above the skill rows.
        heading = self._heading("How to use Alexa Skills")
        heading.scroll_into_view_if_needed()
        expect(heading).to_be_visible()

    def expect_core_sections(self, names: list[str] | None = None) -> None:
        # Step 1: Each skill row is listed
        missing = []
        for name in names or CORE_SECTIONS:
            heading = self._heading(name)
            try:
                heading.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Alexa Skills sections: {missing}"

    def expect_priced_skill(self) -> None:
        # A skill card shows a dollar price. Free skills show $0.00.
        price = self.page.locator(AlexaSkillsLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Alexa Skill has no price: {text!r}"
        )
