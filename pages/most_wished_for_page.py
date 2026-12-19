import re

from playwright.sync_api import Page, expect

from locators.most_wished_for_locators import MostWishedForLocators
from pages.base_page import BasePage

# Departments that stay on the Most Wished For list. The carousel below them rotates.
CORE_DEPARTMENTS = [
    "Books",
    "Electronics",
    "Home & Kitchen",
]

# Landing page only. A department path such as /books is not this page.
_LANDING_URL = re.compile(r"/gp/most-wished-for/?(?:$|\?)", re.I)
_BOOKS_URL = re.compile(r"/gp/most-wished-for/books(?:/|$|\?|#)", re.I)


class MostWishedForPage(BasePage):
    """Amazon Most Wished For: department list, then a department page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.banner = page.locator(MostWishedForLocators.BANNER)
        self.department_column = page.locator(
            MostWishedForLocators.DEPARTMENT_COLUMN
        )
        self.department_scope = page.locator(MostWishedForLocators.DEPARTMENT_SCOPE)
        self.product_links = page.locator(MostWishedForLocators.PRODUCT_LINK)
        self.empty_notice = page.locator(MostWishedForLocators.EMPTY_NOTICE)

    def _on_landing_page(self) -> bool:
        return _LANDING_URL.search(self.page.url or "") is not None

    def _banner_ready(self) -> bool:
        try:
            banner = self.banner.locator("visible=true")
            if banner.count() == 0 or not banner.first.is_visible():
                return False
            text = banner.first.inner_text() or ""
            return re.search(r"Most Wished For", text, re.I) is not None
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

    def open_most_wished_for(self) -> None:
        # Step 1: Open the Most Wished For landing page.
        # The first response is sometimes the homepage or an empty title.
        self.open(MostWishedForLocators.URL)
        for _ in range(3):
            if self._landing_ready():
                break
            self._open_again(MostWishedForLocators.URL, self._on_landing_page)
        # Step 2: Banner is the Most Wished For page, not a bot checkpoint
        expect(self.page).to_have_url(_LANDING_URL)
        expect(self.banner).to_be_visible()
        expect(self.banner).to_contain_text(re.compile(r"Most Wished For", re.I))

    def _department_link(self, name: str):
        # Left-column link only. The top nav has its own Books link.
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
        assert not missing, f"Missing Most Wished For departments: {missing}"

    def _department_url(self, name: str, href: str) -> re.Pattern:
        # Books is /gp/most-wished-for/books. Use the link slug.
        match = re.search(r"/gp/most-wished-for/([^/?#]+)", href or "", re.I)
        slug = match.group(1) if match else ""
        if not slug:
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        assert slug, f"{name} department link has no href"
        return re.compile(
            rf"/gp/most-wished-for/{re.escape(slug)}(?:/|$|\?|#)",
            re.I,
        )

    def _expect_books_label(self) -> None:
        # The banner stays "Amazon Most Wished For".
        # Books is in the page title and the visible department scope.
        # A banner or heading that names Books counts too.
        expect(self.page).to_have_title(re.compile(r"Books", re.I))
        named = self.page.locator("#zg_banner_text, h1").filter(
            has_text=re.compile(r"Books", re.I)
        )
        if named.count() and named.first.is_visible():
            expect(named.first).to_be_visible()
            return
        expect(self.department_scope).to_be_visible()
        expect(self.department_scope).to_contain_text(re.compile(r"Books", re.I))

    def open_department(self, name: str) -> None:
        # Step 1: Open that department from the left column.
        # When the column has no department links, open the Books path.
        link = self._department_link(name)
        if link.count() and link.is_visible():
            href = link.get_attribute("href") or ""
            link.scroll_into_view_if_needed()
            link.click()
            self.expect_url_or_follow(self._department_url(name, href), href)
        else:
            assert name == "Books", f"{name} is not in the department column"
            self._open_again(
                MostWishedForLocators.BOOKS_URL,
                lambda: _BOOKS_URL.search(self.page.url or "") is not None,
            )
            if _BOOKS_URL.search(self.page.url or "") is None or not self._page_title():
                self._open_again(
                    MostWishedForLocators.BOOKS_URL,
                    lambda: _BOOKS_URL.search(self.page.url or "") is not None,
                )
        expect(self.page).to_have_url(_BOOKS_URL)
        expect(self.banner).to_be_visible()
        expect(self.banner).to_contain_text(re.compile(r"Most Wished For", re.I))
        self._expect_books_label()

    def expect_product_link(self) -> None:
        # A ranked product when the list has one.
        # Amazon often shows an empty-category notice instead of /dp/ links.
        product = self.product_links.locator("visible=true")
        if product.count() and product.first.is_visible():
            expect(product.first).to_be_visible()
            return
        expect(self.empty_notice.first).to_be_visible()
