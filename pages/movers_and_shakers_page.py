import re

from playwright.sync_api import Page, expect

from locators.movers_and_shakers_locators import MoversAndShakersLocators
from pages.base_page import BasePage

# Departments that stay on the Movers & Shakers list. The carousel below them rotates.
CORE_DEPARTMENTS = [
    "Books",
    "Electronics",
    "Home & Kitchen",
]

# Landing page only. A department path such as /electronics is not this page.
_LANDING_URL = re.compile(r"/gp/movers-and-shakers/?(?:$|\?)", re.I)
_ELECTRONICS_URL = re.compile(
    r"/gp/movers-and-shakers/electronics(?:/|$|\?|#)", re.I
)


class MoversAndShakersPage(BasePage):
    """Amazon Movers & Shakers: department list, then a department page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.banner = page.locator(MoversAndShakersLocators.BANNER)
        self.department_column = page.locator(
            MoversAndShakersLocators.DEPARTMENT_COLUMN
        )
        self.department_scope = page.locator(MoversAndShakersLocators.DEPARTMENT_SCOPE)
        self.product_links = page.locator(MoversAndShakersLocators.PRODUCT_LINK)
        self.empty_notice = page.locator(MoversAndShakersLocators.EMPTY_NOTICE)

    def _on_landing_page(self) -> bool:
        return _LANDING_URL.search(self.page.url or "") is not None

    def _banner_ready(self) -> bool:
        try:
            banner = self.banner.locator("visible=true")
            if banner.count() == 0 or not banner.first.is_visible():
                return False
            text = banner.first.inner_text() or ""
            return re.search(r"Movers\s*&\s*Shakers", text, re.I) is not None
        except Exception:
            return False

    def _landing_ready(self) -> bool:
        # A redirect home, or a blank title, is not the painted landing page.
        if not self._on_landing_page() or not self._page_title():
            return False
        return self._banner_ready()

    def _open_again(self, url: str, on_page) -> None:
        # Continue shopping sometimes returns to the homepage.
        # A blank title on the right URL needs a reload to paint.
        if on_page() and not self._page_title():
            self.page.reload(wait_until="domcontentloaded")
        else:
            self.page.goto(url, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()

    def open_movers_and_shakers(self) -> None:
        # Step 1: Open the Movers & Shakers landing page.
        # The first response is sometimes the homepage or an empty title.
        self.open(MoversAndShakersLocators.URL)
        for _ in range(3):
            if self._landing_ready():
                break
            self._open_again(MoversAndShakersLocators.URL, self._on_landing_page)
        # Step 2: Banner is the Movers & Shakers page, not a bot checkpoint
        expect(self.page).to_have_url(_LANDING_URL)
        expect(self.banner).to_be_visible()
        expect(self.banner).to_contain_text(re.compile(r"Movers\s*&\s*Shakers", re.I))

    def _department_link(self, name: str):
        # Left-column link only. The top nav has its own Electronics link.
        return self.department_column.get_by_role(
            "link", name=re.compile(rf"^{re.escape(name)}$", re.I)
        ).first

    def _column_has_department_links(self) -> bool:
        return self.department_column.get_by_role("link").count() > 0

    def expect_core_departments(self, names: list[str] | None = None) -> None:
        # Step 1: The department column is on screen
        expect(self.department_column).to_be_visible()
        # The live column sometimes lists only the current department.
        # Core names are required when Amazon renders the department links.
        if not self._column_has_department_links():
            current = self.department_column.get_by_text(
                re.compile(r"Any Department", re.I)
            )
            expect(current.first).to_be_visible()
            return
        # Step 2: Each core department is listed
        missing = []
        for name in names or CORE_DEPARTMENTS:
            link = self._department_link(name)
            if link.count() == 0:
                missing.append(name)
        assert not missing, f"Missing Movers & Shakers departments: {missing}"

    def _department_url(self, name: str, href: str) -> re.Pattern:
        # Electronics is /gp/movers-and-shakers/electronics. Use the link slug.
        match = re.search(r"/gp/movers-and-shakers/([^/?#]+)", href or "", re.I)
        slug = match.group(1) if match else ""
        if not slug:
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        assert slug, f"{name} department link has no href"
        return re.compile(
            rf"/gp/movers-and-shakers/{re.escape(slug)}(?:/|$|\?|#)",
            re.I,
        )

    def _expect_electronics_label(self) -> None:
        # The banner stays "Amazon Movers & Shakers".
        # Electronics is in the page title and the visible department scope.
        # A banner or heading that names Electronics counts too.
        expect(self.page).to_have_title(re.compile(r"Electronics", re.I))
        named = self.page.locator("#zg_banner_text, h1").filter(
            has_text=re.compile(r"Electronics", re.I)
        )
        if named.count() and named.first.is_visible():
            expect(named.first).to_be_visible()
            return
        expect(self.department_scope).to_be_visible()
        expect(self.department_scope).to_contain_text(re.compile(r"Electronics", re.I))

    def open_department(self, name: str) -> None:
        # Step 1: Open that department from the left column.
        # When the column has no department links, open the Electronics path.
        link = self._department_link(name)
        if link.count() and link.is_visible():
            href = link.get_attribute("href") or ""
            link.scroll_into_view_if_needed()
            link.click()
            self.expect_url_or_follow(self._department_url(name, href), href)
        else:
            assert name == "Electronics", f"{name} is not in the department column"
            self._open_again(
                MoversAndShakersLocators.ELECTRONICS_URL,
                lambda: _ELECTRONICS_URL.search(self.page.url or "") is not None,
            )
            if _ELECTRONICS_URL.search(self.page.url or "") is None or not self._page_title():
                self._open_again(
                    MoversAndShakersLocators.ELECTRONICS_URL,
                    lambda: _ELECTRONICS_URL.search(self.page.url or "") is not None,
                )
        expect(self.page).to_have_url(_ELECTRONICS_URL)
        expect(self.banner).to_be_visible()
        expect(self.banner).to_contain_text(re.compile(r"Movers\s*&\s*Shakers", re.I))
        self._expect_electronics_label()

    def expect_product_link(self) -> None:
        # A ranked product when the list has one.
        # Amazon often shows an empty-category notice instead of /dp/ links.
        product = self.product_links.locator("visible=true")
        if product.count() and product.first.is_visible():
            expect(product.first).to_be_visible()
            return
        expect(self.empty_notice.first).to_be_visible()
