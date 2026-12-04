import re

from playwright.sync_api import Page, expect

from locators.amazon_kids_locators import AmazonKidsLocators
from pages.base_page import BasePage

# Feature labels that stay on the Amazon Kids page. Promo tiles rotate.
CORE_FEATURES = [
    "Built for kids",
    "Age-appropriate",
    "Kids+ included",
]

# Age bands under "For every age and stage". The dash may be an en dash.
AGE_GROUPS = [
    "Ages 3–5",
    "Ages 6–9",
    "Ages 10–12",
]


def _label_pattern(name: str) -> re.Pattern:
    # Age labels use an en dash. A hyphen is the same label.
    pieces = re.split(r"[\u2013\-]", name)
    body = r"[\u2013\-]".join(re.escape(piece) for piece in pieces)
    return re.compile(rf"^\s*{body}\s*$", re.I)


class AmazonKidsPage(BasePage):
    """Amazon Kids: age groups, then a priced kids device."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def _heading(self, name: str):
        return self.page.get_by_role("heading", name=_label_pattern(name)).first

    def _kids_ready(self) -> bool:
        # The document title says Kids, and a feature heading has painted.
        try:
            title = self.page.title() or ""
            if not re.search(r"Kids", title, re.I):
                return False
            heading = self._heading(CORE_FEATURES[0])
            return heading.count() > 0 and heading.is_visible()
        except Exception:
            return False

    def open_amazon_kids(self) -> None:
        # Step 1: Open Amazon Kids.
        # The first response is sometimes a shell with no age groups.
        self.open(AmazonKidsLocators.URL)
        for _ in range(2):
            if self._kids_ready():
                break
            # A reload paints the store. A second goto of the same URL does not.
            self.page.reload(wait_until="domcontentloaded")
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
        # Step 2: Amazon Kids is showing, not a bot checkpoint.
        # /kids redirects to the kids devices browse node.
        expect(self.page).to_have_url(re.compile(r"node=221942410011(?:&|$)"))
        self.expect_title(re.compile(r"Amazon Devices for Kids|Amazon Kids", re.I))
        expect(self._heading(CORE_FEATURES[0])).to_be_visible()

    def expect_core_features(self, names: list[str] | None = None) -> None:
        # Step 1: Each device feature is listed
        missing = []
        for name in names or CORE_FEATURES:
            heading = self._heading(name)
            try:
                heading.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Amazon Kids features: {missing}"

    def expect_age_groups(self, names: list[str] | None = None) -> None:
        # The age bands stay under "For every age and stage".
        missing = []
        for name in names or AGE_GROUPS:
            heading = self._heading(name)
            try:
                heading.scroll_into_view_if_needed(timeout=3000)
                visible = heading.count() > 0 and heading.is_visible()
            except Exception:
                visible = False
            if not visible:
                missing.append(name)
        assert not missing, f"Missing Amazon Kids age groups: {missing}"

    def expect_priced_product(self) -> None:
        # A kids device card shows a dollar price.
        price = self.page.locator(AmazonKidsLocators.PRODUCT_PRICE).first
        expect(price).to_be_attached()
        text = " ".join((price.text_content() or "").split())
        assert re.search(r"\$\s*\d", text), (
            f"Amazon Kids device has no price: {text!r}"
        )
