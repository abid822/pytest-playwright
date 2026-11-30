import re

from playwright.sync_api import Page, expect

from locators.deals_locators import DealsLocators
from pages.base_page import BasePage

# Filters that stay on Today's Deals. The bubble id changes on a seasonal
# event page, and Electronics / Home / Books can be department radios there.
CORE_FILTERS = [
    ("Lightning deals", ("deals-collection-lightning-deals", "deal-collection-lightning")),
    ("Electronics", ("electronics",)),
    ("Home", ("home",)),
    ("Books", ("books",)),
]

# "Home" is "Home & Kitchen" on the seasonal department list.
DEPARTMENT_LABEL = {
    "Lightning deals": re.compile(r"^\s*Lightning deals\s*$", re.I),
    "Electronics": re.compile(r"^\s*Electronics\s*$", re.I),
    "Home": re.compile(r"^\s*Home(?:\s*&\s*Kitchen)?\s*$", re.I),
    "Books": re.compile(r"^\s*Books\s*$", re.I),
}

# /deals redirects to the event page while that event is running.
DEAL_URL = re.compile(
    r"/(?:deals|gp/goldbox|cyber[-_]?monday|black[-_]?friday|prime[-_]?day)(?![A-Za-z])",
    re.I,
)
DEAL_TITLE = re.compile(r"Today's Deals|Cyber Monday|Black Friday|Prime Day", re.I)


class DealsPage(BasePage):
    """Amazon Today's Deals: filter bubbles and priced deal cards."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cards = page.locator(DealsLocators.PRODUCT_CARD)

    def open_deals(self) -> None:
        # Step 1: Open Today's Deals. A seasonal event redirects /deals.
        self.open(DealsLocators.URL)
        # Step 2: The deals page is showing, not a bot checkpoint
        self.dismiss_continue_shopping()
        if DEAL_URL.search(self.page.url or "") is None and not DEAL_TITLE.search(self._page_title()):
            expect(self.page).to_have_url(DEAL_URL)
        self.expect_title(DEAL_TITLE)

    def _bubble_selector(self, suffixes: tuple[str, ...]) -> str:
        # Desktop uses filter-bubble-*. Mobile web uses bubble-*.
        return ", ".join(
            DealsLocators.FILTER_BUBBLE.format(suffix=suffix) for suffix in suffixes
        )

    def _reveal_departments(self) -> None:
        # The seasonal page hides Electronics, Home, and Books until See more.
        # A second click collapses the list, so only open it when it is short.
        if self.page.locator("[data-testid^='filter-departments-']").count() > 8:
            return
        more = self.page.get_by_role(
            "button", name=re.compile(r"See more filter options,\s*Department", re.I)
        )
        if more.count() and more.first.is_visible():
            more.first.click()

    def _department(self, name: str):
        pattern = DEPARTMENT_LABEL.get(name, re.compile(rf"^\s*{re.escape(name)}\s*$", re.I))
        return self.page.locator("[data-testid^='filter-departments-']").filter(has_text=pattern)

    def _filter_present(self, name: str, suffixes: tuple[str, ...]) -> bool:
        if self.page.locator(self._bubble_selector(suffixes)).count() > 0:
            return True
        return self._department(name).count() > 0

    def expect_core_filters(
        self, filters: list[tuple[str, tuple[str, ...]]] | None = None
    ) -> None:
        # Each core filter is a bubble, or a department radio on an event page.
        self._reveal_departments()
        missing = []
        for name, suffixes in filters or CORE_FILTERS:
            if not self._filter_present(name, suffixes):
                missing.append(name)
        assert not missing, f"Missing Today's Deals filters: {missing}"

    def _on_deals_url(self) -> None:
        if DEAL_URL.search(self.page.url or "") is None and not DEAL_TITLE.search(self._page_title()):
            expect(self.page).to_have_url(DEAL_URL)

    def open_filter(self, name: str, suffix: str) -> None:
        # Step 1: Bubble ids differ on a seasonal page. Try the caller's id
        # and the known aliases, then the department radio.
        known = next((item[1] for item in CORE_FILTERS if item[0] == name), ())
        suffixes = tuple(dict.fromkeys((suffix, *known)))
        self._reveal_departments()
        bubbles = self.page.locator(self._bubble_selector(suffixes))
        if bubbles.count() > 0:
            bubble = bubbles.first
            expect(bubble).to_be_attached()
            bubble.scroll_into_view_if_needed()
            expect(bubble).to_be_visible()
            expect(bubble).to_be_enabled()
            expect(bubble).to_have_accessible_name(re.compile(rf"^{re.escape(name)}$", re.I))
            testid = bubble.get_attribute("data-testid") or ""
            bubble.click()
            # Step 2: The deals URL records the filter and the bubble is selected
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
            matched = re.search(r"(?:filter-bubble-|bubble-)(.+)$", testid)
            assert matched, f"{name} filter has no bubble id"
            expect(self.page).to_have_url(
                re.compile(rf"[?&]bubble-id={re.escape(matched.group(1))}(?:&|$)")
            )
            expect(self.page.locator(f"[data-testid='{testid}']").first).to_have_attribute(
                "aria-pressed", "true"
            )
            return
        # Department radio. The icon sits on top of the input, so click the label.
        # Choosing it nests subcategories under the same node, so match the
        # department id in the URL instead of the label text after the click.
        dept = self._department(name)
        expect(dept.first).to_be_attached()
        radio = dept.locator("input[type='radio']").first
        value = radio.get_attribute("value") or ""
        assert value, f"{name} department has no value"
        label = dept.locator("label").first
        label.scroll_into_view_if_needed()
        expect(label).to_be_visible()
        label.click()
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(re.escape(value)))
        self._on_deals_url()

    def _product_title(self, card) -> str:
        # The discount badge is also a product-card link. Prefer the title.
        links = card.locator(DealsLocators.PRODUCT_LINK)
        fallback = ""
        for i in range(min(links.count(), 6)):
            text = " ".join((links.nth(i).inner_text() or "").split())
            if len(text) > len(fallback):
                fallback = text
            if re.search(r"%\s*off|\bdeal\b", text, re.I):
                continue
            if re.search(r"[A-Za-z]{3}", text):
                return text
        return fallback

    def expect_priced_deal_cards(self) -> None:
        # The grid lists products, and the first card has a title plus a price or discount.
        expect(self.cards.first).to_be_visible()
        assert self.cards.count() >= 2, "Today's Deals listed fewer than two products"
        card = self.cards.first
        title = self._product_title(card)
        assert title, "Deal card has no product title"
        text = " ".join((card.inner_text() or "").split())
        assert re.search(r"\$\s*\d|%\s*off", text, re.I), (
            f"Deal card has no price or discount: {text[:180]}"
        )
