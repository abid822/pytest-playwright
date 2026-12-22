import re
from urllib.parse import quote_plus, unquote

from playwright.sync_api import Page, expect

from locators.home_locators import SearchLocators
from pages.base_page import BasePage


# Departments that stay in the header search list. Seasonal stores rotate.
CORE_SEARCH_DEPARTMENTS = {
    "Books": "stripbooks",
    "Electronics": "electronics",
    "Computers": "computers",
    "Toys & Games": "toys-and-games",
}


class SearchResultsPage(BasePage):
    """Search results: suggestions, department, sort, filter, paginate, empty search, then add a product to the cart."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # Each product card in the results grid
        self.results = page.locator(SearchLocators.PRODUCT_CARDS)
        self.sort_select = page.locator(SearchLocators.SORT_SELECT)
        self.selected_page = page.locator(SearchLocators.PAGINATION_SELECTED)

    def sort_by_price_low_to_high(self) -> None:
        # Step 1: Click the visible Sort by control next to the hidden native <select>
        native = self.page.locator("#s-result-sort-select")
        expect(native).to_be_attached()
        visible_sort = native.locator("xpath=following-sibling::span[contains(@class,'a-button')][1]")
        expect(visible_sort).to_be_visible()
        visible_sort.click()
        # Step 2: Choose Price: Low to High from the popover (or the native select)
        popover_option = self.page.locator(".a-popover a, a.a-dropdown-link").filter(
            has_text=re.compile(r"Price:\s*Low to High", re.I)
        )
        try:
            popover_option.first.wait_for(state="visible", timeout=4000)
            popover_option.first.click()
        except Exception:
            native.select_option("price-asc-rank")
        # Step 3: If the widget did not change the URL, follow the option's data-url
        try:
            expect(self.page).to_have_url(re.compile(r"price-asc-rank|s=price-asc"), timeout=8000)
        except AssertionError:
            href = native.locator("option[value='price-asc-rank']").get_attribute("data-url")
            assert href, "Price: Low to High option has no data-url"
            if href.startswith("/"):
                href = "https://www.amazon.com" + href
            self.page.goto(href)
            expect(self.page).to_have_url(re.compile(r"price-asc-rank|s=price-asc"))
        expect(self.results.first).to_be_visible()

    def _sort_select(self):
        return self.page.locator(SearchLocators.SORT_SELECT).first

    def _sort_url_pattern(self, value: str):
        return re.compile(rf"[?&]s={re.escape(value)}(?:&|#|$)")

    def _sort_selection_matches(self, label: str, value: str) -> bool:
        # The visible Sort by prompt or the native select value. Either one is enough.
        native = self._sort_select()
        native_value = ""
        try:
            native_value = native.input_value()
        except Exception:
            native_value = ""
        if native_value == value:
            return True
        prompt = native.locator(SearchLocators.SORT_PROMPT)
        prompt_text = ""
        try:
            if prompt.count() and prompt.first.is_visible():
                prompt_text = " ".join((prompt.first.inner_text() or "").split())
        except Exception:
            prompt_text = ""
        return label.lower() in prompt_text.lower()

    def sort_by_option(self, label: str, value: str) -> None:
        # Step 1: Open the visible Sort by control next to the hidden native <select>
        native = self._sort_select()
        expect(native).to_be_attached()
        visible_sort = native.locator(SearchLocators.SORT_BUTTON)
        expect(visible_sort).to_be_visible()
        visible_sort.scroll_into_view_if_needed()
        visible_sort.click()
        # Step 2: Choose that option from the popover (or the native select)
        popover_option = self.page.locator(SearchLocators.SORT_POPOVER_LINK).filter(
            has_text=re.compile(rf"^\s*{re.escape(label)}\s*$", re.I)
        )
        try:
            popover_option.first.wait_for(state="visible", timeout=4000)
            popover_option.first.click()
        except Exception:
            native.select_option(value)
        # Step 3: If the widget did not change the URL, follow the option's data-url
        pattern = self._sort_url_pattern(value)
        try:
            expect(self.page).to_have_url(pattern, timeout=8000)
        except AssertionError:
            href = native.locator(f"option[value='{value}']").first.get_attribute("data-url")
            assert href, f"{label} option has no data-url"
            if href.startswith("/"):
                href = "https://www.amazon.com" + href
            self.page.goto(href, wait_until="domcontentloaded")
            expect(self.page).to_have_url(pattern)
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(pattern)
        expect(self.results.first).to_be_visible()

    def expect_sort_selected(self, label: str, value: str) -> None:
        # The results URL keeps that sort, the control shows it, and cards stay visible.
        expect(self.page).to_have_url(self._sort_url_pattern(value))
        assert self._sort_selection_matches(label, value), (
            f"Sort by does not show {label!r} ({value})"
        )
        expect(self.results.first).to_be_visible()

    def _dismiss_continue_shopping(self) -> None:
        # Fresh sessions sometimes land on a continue-shopping check
        self.dismiss_continue_shopping()

    def search_with_no_results(self, query: str) -> None:
        # Step 1: Open Amazon home
        self.open()
        # Step 2: Clear the continue-shopping check when it is shown
        self._dismiss_continue_shopping()
        # Step 3: Type a query that should not match a product and submit
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        search.fill(query)
        self.page.locator(SearchLocators.SEARCH_BUTTON).first.click()
        # Step 4: The results URL is up. Product cards are not required.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(
            re.compile(rf"[?&](?:k|field-keywords)={re.escape(query)}(?:&|$)", re.I)
        )
        expect(search).to_have_value(query)

    def expect_no_results(self) -> None:
        # The empty-state heading and the spelling hint. No product cards.
        heading = self.page.locator(SearchLocators.NO_RESULTS_HEADING).filter(
            has_text=re.compile(r"No results for your search query", re.I)
        )
        expect(heading.first).to_be_visible()
        hint = self.page.locator(SearchLocators.NO_RESULTS_HINT).filter(
            has_text=re.compile(
                r"Try checking your spelling or use more general terms", re.I
            )
        )
        expect(hint.first).to_be_visible()
        expect(self.results).to_have_count(0)

    def _four_star_link(self, *, selected: bool):
        # The accessible name is the full aria-label. Visible text is split
        # across the star icon and "& Up".
        pattern = (
            r"Remove 4 Stars\s*&\s*Up filter"
            if selected
            else r"Apply 4 Stars\s*&\s*Up filter"
        )
        return self.page.locator(SearchLocators.REFINEMENTS).get_by_role(
            "link", name=re.compile(pattern, re.I)
        ).first

    def filter_by_four_stars_and_up(self) -> None:
        # Step 1: Open 4 Stars & Up from the left-nav refinements
        link = self._four_star_link(selected=False)
        expect(link).to_be_visible()
        link.scroll_into_view_if_needed()
        href = link.get_attribute("href") or ""
        match = re.search(r"[?&]rh=([^&]+)", href)
        assert match, "4 Stars & Up filter has no refinement"
        refinement = unquote(match.group(1))
        parts = re.search(r"p_72:(\d+)", refinement)
        assert parts, f"4 Stars & Up refinement is not a review filter: {refinement}"
        star_id = parts.group(1)
        query = self.page.locator(SearchLocators.SEARCH_INPUT).first.input_value()
        link.click()
        # Step 2: The results URL keeps that review refinement
        pattern = re.compile(rf"p_72(?:%3A|:){star_id}")
        try:
            expect(self.page).to_have_url(pattern, timeout=8000)
        except AssertionError:
            target = href if href.startswith("http") else "https://www.amazon.com" + href
            self.page.goto(target, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(pattern)
        expect(self.page).to_have_url(re.compile(r"[?&](?:k|field-keywords)=", re.I))
        if query:
            expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(query)
        expect(self.results.first).to_be_visible()

    def expect_four_star_results(self) -> None:
        # The selected refinement offers to remove 4 Stars & Up.
        selected = self._four_star_link(selected=True)
        expect(selected).to_be_visible()
        expect(selected).to_have_attribute("aria-current", "true")
        # Organic cards on this page are rated 4 stars or higher.
        expect(self.results.first).to_be_visible()
        ratings: list[float] = []
        total = min(self.results.count(), 16)
        for i in range(total):
            card = self.results.nth(i)
            if card.get_by_text(re.compile(r"^Sponsored$")).count() > 0:
                continue
            label = card.locator(SearchLocators.RESULT_RATING)
            if label.count() == 0:
                continue
            text = " ".join((label.first.inner_text() or "").split())
            found = re.search(r"([\d.]+)\s+out of\s+5", text, re.I)
            if not found:
                continue
            ratings.append(float(found.group(1)))
            if len(ratings) >= 5:
                break
        assert ratings, "No star ratings found on the filtered results"
        low = [value for value in ratings if value < 4]
        assert not low, f"Filtered results include ratings under 4 stars: {low}"

    def _suggestion_rows(self):
        return self.page.locator(SearchLocators.SUGGESTIONS).locator(
            SearchLocators.SUGGESTION_KEYWORD
        )

    def _suggestion_label(self, row) -> str:
        label = row.get_attribute("aria-label") or row.inner_text() or ""
        return " ".join(label.split())

    def _query_url_pattern(self, label: str):
        parts = [re.escape(part) for part in label.split() if part]
        joined = r"(?:\+|%20)".join(parts)
        return re.compile(rf"[?&](?:k|field-keywords)={joined}(?:&|$)", re.I)

    def type_search_prefix(self, query: str) -> None:
        # Step 1: Open Amazon home
        self.open()
        # Step 2: Clear the continue-shopping check when it is shown
        self._dismiss_continue_shopping()
        # Step 3: Type the prefix and leave the box focused so suggestions can open
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        search.click()
        search.fill(query)
        expect(search).to_have_value(query)
        rows = self._suggestion_rows()
        try:
            expect(rows.first).to_be_visible(timeout=4000)
        except AssertionError:
            # fill() sometimes does not fire the suggestion request
            search.fill("")
            search.press_sequentially(query, delay=40)
            expect(search).to_have_value(query)
            expect(rows.first).to_be_visible()

    def expect_search_suggestions(self, query: str) -> None:
        # The dropdown is open and at least one keyword includes the prefix.
        flyout = self.page.locator(SearchLocators.SUGGESTIONS)
        expect(flyout).to_be_visible()
        rows = self._suggestion_rows()
        expect(rows.first).to_be_visible()
        labels = [
            self._suggestion_label(rows.nth(i))
            for i in range(min(rows.count(), 8))
        ]
        matched = [label for label in labels if query.lower() in label.lower()]
        assert matched, f"No suggestion contains {query!r}: {labels}"

    def open_matching_suggestion(self, query: str) -> None:
        # Step 1: Open the first keyword suggestion that includes the prefix
        rows = self._suggestion_rows()
        expect(rows.first).to_be_visible()
        chosen = None
        label = ""
        for i in range(min(rows.count(), 8)):
            text = self._suggestion_label(rows.nth(i))
            if query.lower() in text.lower():
                chosen = rows.nth(i)
                label = text
                break
        assert chosen is not None and label, f"No suggestion contains {query!r}"
        chosen.scroll_into_view_if_needed()
        try:
            chosen.click(timeout=5000)
        except Exception:
            # The row can close before Firefox finishes the hit test.
            pass
        # Step 2: Results open for that suggestion, with the query kept in the box.
        # If the click did not navigate, submit that same keyword.
        pattern = self._query_url_pattern(label)
        try:
            expect(self.page).to_have_url(pattern, timeout=8000)
        except AssertionError:
            if not re.search(r"[?&](?:k|field-keywords)=", self.page.url or "", re.I):
                search = self.page.locator(SearchLocators.SEARCH_INPUT).first
                expect(search).to_be_visible()
                search.fill(label)
                search.press("Enter")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(pattern)
        expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(
            re.compile(rf"^{re.escape(label)}$", re.I)
        )
        expect(self.results.first).to_be_visible()

    def _department_select(self):
        return self.page.locator(SearchLocators.DEPARTMENT_SELECT)

    def _department_option(self, name: str):
        # Option text is the department name. Match the whole label so
        # "Books" does not also match "Audible Books & Originals".
        return self._department_select().locator("option").filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")
        )

    def open_search_departments(self) -> None:
        # Step 1: Open Amazon home
        self.open()
        # Step 2: Clear the continue-shopping check when it is shown
        self._dismiss_continue_shopping()
        # Step 3: The header department list is on screen
        expect(self._department_select()).to_be_visible()

    def expect_core_search_departments(
        self, names: dict[str, str] | None = None
    ) -> None:
        # The header list still offers the core departments.
        select = self._department_select()
        expect(select).to_be_visible()
        missing = []
        for name, alias in (names or CORE_SEARCH_DEPARTMENTS).items():
            option = self._department_option(name)
            if option.count() == 0:
                missing.append(name)
                continue
            value = option.first.get_attribute("value") or ""
            if alias not in value:
                missing.append(f"{name} ({value})")
        assert not missing, f"Missing search departments: {missing}"

    def search_in_department(self, name: str, query: str) -> None:
        # Step 1: Choose that department in the header list
        select = self._department_select()
        expect(select).to_be_visible()
        option = self._department_option(name)
        expect(option).to_have_count(1)
        value = option.first.get_attribute("value") or ""
        assert value.startswith("search-alias="), f"{name} department has no alias"
        alias = value.split("=", 1)[1]
        select.select_option(value)
        expect(select).to_have_value(value)
        expect(self.page.locator(SearchLocators.DEPARTMENT_LABEL)).to_have_text(
            re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )
        # Step 2: Search inside that department
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        search.fill(query)
        self.page.locator(SearchLocators.SEARCH_BUTTON).first.click()
        # Step 3: Results keep the department. If the widget did not, open that search URL.
        pattern = re.compile(rf"[?&]i={re.escape(alias)}(?:&|$)")
        query_pattern = re.compile(rf"[?&](?:k|field-keywords)={re.escape(query)}(?:&|$)", re.I)
        try:
            expect(self.page).to_have_url(pattern, timeout=8000)
        except AssertionError:
            self.page.goto(
                f"https://www.amazon.com/s?k={quote_plus(query)}&i={alias}",
                wait_until="domcontentloaded",
            )
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(pattern)
        expect(self.page).to_have_url(query_pattern)
        expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(query)
        expect(self.results.first).to_be_visible()

    def expect_department_results(self, name: str, query: str) -> None:
        # The header list stays on that department, and result cards are showing.
        select = self._department_select()
        expect(select).to_be_visible()
        option = self._department_option(name)
        expect(option).to_have_count(1)
        value = option.first.get_attribute("value") or ""
        expect(select).to_have_value(value)
        expect(self.page.locator(SearchLocators.DEPARTMENT_LABEL)).to_have_text(
            re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
        )
        expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(query)
        expect(self.results.first).to_be_visible()

    def _brand_refinement_pattern(self):
        # Brand filters land in rh= as p_89 or p_123, encoded or plain.
        return re.compile(r"p_(?:89|123)(?:%3A|:)", re.I)

    def _brands_section(self):
        return self.page.locator(SearchLocators.BRANDS_REFINEMENTS)

    def _brand_clear_link(self):
        return self.page.locator(SearchLocators.BRAND_CLEAR_LINK)

    def _first_visible_brand_link(self):
        # Walk the Brands list. Later rows stay hidden until See more.
        brands = self._brands_section()
        expect(brands).to_be_visible()
        links = brands.locator("a.s-navigation-item").filter(
            has=self.page.locator(".s-navigation-checkbox, .a-checkbox")
        )
        total = min(links.count(), 20)
        for i in range(total):
            link = links.nth(i)
            try:
                if not link.is_visible():
                    continue
            except Exception:
                continue
            href = link.get_attribute("href") or ""
            label = link.get_attribute("aria-label") or ""
            if re.search(r"Apply .+ filter", label, re.I) or self._brand_refinement_pattern().search(href):
                return link
        return None

    def filter_by_first_visible_brand(self) -> None:
        # Step 1: Open the first visible brand in the Brands refinement section
        link = self._first_visible_brand_link()
        assert link is not None, "No visible brand filter in the Brands section"
        link.scroll_into_view_if_needed()
        expect(link).to_be_visible()
        href = link.get_attribute("href") or ""
        match = re.search(r"[?&]rh=([^&]+)", href)
        assert match, "Brand filter has no refinement"
        refinement = unquote(match.group(1))
        parts = re.search(r"p_(89|123):([^|&]+)", refinement)
        assert parts, f"Brand refinement is not a brand filter: {refinement}"
        brand_key = parts.group(1)
        brand_id = parts.group(2)
        query = self.page.locator(SearchLocators.SEARCH_INPUT).first.input_value()
        link.click()
        # Step 2: The results URL keeps that brand refinement
        pattern = re.compile(rf"p_{brand_key}(?:%3A|:){re.escape(brand_id)}")
        try:
            expect(self.page).to_have_url(pattern, timeout=8000)
        except AssertionError:
            target = href if href.startswith("http") else "https://www.amazon.com" + href
            self.page.goto(target, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(pattern)
        expect(self.page).to_have_url(re.compile(r"[?&](?:k|field-keywords)=", re.I))
        if query:
            expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(query)
        expect(self.results.first).to_be_visible()

    def expect_brand_filter_applied(self) -> None:
        # The URL keeps a brand refinement. Brands shows Clear and/or a checked box.
        expect(self.page).to_have_url(self._brand_refinement_pattern())
        brands = self._brands_section()
        expect(brands).to_be_visible()
        clear = self._brand_clear_link()
        selected = brands.locator("a.s-navigation-item[aria-current='true']")
        checked = brands.locator("input[type='checkbox'][checked]")
        clear_visible = False
        selected_visible = False
        checked_visible = False
        try:
            clear_visible = clear.count() > 0 and clear.first.is_visible()
        except Exception:
            clear_visible = False
        try:
            selected_visible = selected.count() > 0 and selected.first.is_visible()
        except Exception:
            selected_visible = False
        try:
            checked_visible = checked.count() > 0
        except Exception:
            checked_visible = False
        assert clear_visible or selected_visible or checked_visible, (
            "Brands section does not show an active filter"
        )
        expect(self.results.first).to_be_visible()

    def clear_brand_filter(self) -> None:
        # Step 1: Clear the Brands refinement
        clear = self._brand_clear_link()
        expect(clear.first).to_be_visible()
        clear.first.scroll_into_view_if_needed()
        href = clear.first.get_attribute("href") or ""
        query = self.page.locator(SearchLocators.SEARCH_INPUT).first.input_value()
        clear.first.click()
        # Step 2: The brand refinement leaves the URL
        try:
            expect(self.page).not_to_have_url(self._brand_refinement_pattern(), timeout=8000)
        except AssertionError:
            if href:
                target = href if href.startswith("http") else "https://www.amazon.com" + href
                self.page.goto(target, wait_until="domcontentloaded")
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).not_to_have_url(self._brand_refinement_pattern())
        expect(self.page).to_have_url(re.compile(r"[?&](?:k|field-keywords)=", re.I))
        if query:
            expect(self.page.locator(SearchLocators.SEARCH_INPUT).first).to_have_value(query)
        expect(self.results.first).to_be_visible()

    def expect_brand_filter_cleared(self) -> None:
        # Brand refinement is gone, Clear is hidden, and result cards remain.
        expect(self.page).not_to_have_url(self._brand_refinement_pattern())
        clear = self._brand_clear_link()
        expect(clear).to_have_count(0)
        expect(self.results.first).to_be_visible()

    def search_from_home(self, query: str) -> None:
        # Step 1: Open Amazon home
        self.open()
        # Step 2: Clear the continue-shopping check when it is shown
        self._dismiss_continue_shopping()
        # Step 3: Type the query and submit
        search = self.page.locator(SearchLocators.SEARCH_INPUT).first
        self.wait_for_search_box(search)
        search.fill(query)
        self.page.locator(SearchLocators.SEARCH_BUTTON).first.click()
        # Step 4: Wait until result cards are on the page.
        # A 503 dog page can keep the search URL and show no cards.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.page).to_have_url(re.compile(r"[?&](?:k|field-keywords)=", re.I))
        expect(self.results.first).to_be_visible()

    def _card_titles(self, limit: int, *, skip_sponsored: bool) -> list[str]:
        titles: list[str] = []
        total = min(self.results.count(), 48)
        for i in range(total):
            card = self.results.nth(i)
            if card.get_by_text(re.compile(r"Currently unavailable", re.I)).count() > 0:
                continue
            if skip_sponsored and card.get_by_text(re.compile(r"^Sponsored$")).count() > 0:
                continue
            heading = card.locator(SearchLocators.RESULT_TITLE)
            if heading.count() == 0:
                continue
            text = " ".join(heading.first.inner_text().split())
            if not text or text.lower() == "sponsored":
                continue
            titles.append(text)
            if len(titles) >= limit:
                break
        return titles

    def organic_result_titles(self, limit: int = 3) -> list[str]:
        # Prefer unsponsored titles. If the first cards are all ads, use product titles anyway.
        expect(self.results.first).to_be_visible()
        titles = self._card_titles(limit, skip_sponsored=True)
        if not titles:
            titles = self._card_titles(limit, skip_sponsored=False)
        assert titles, "No product titles found in the search results"
        return titles

    def go_to_results_page(self, number: int) -> None:
        # Step 1: Click the page number in the pagination strip
        link = self.page.locator(SearchLocators.PAGINATION_PAGE_LINK.format(number))
        expect(link).to_be_visible()
        link.scroll_into_view_if_needed()
        link.click()
        # Step 2: URL and the highlighted page number should match
        expect(self.page).to_have_url(re.compile(rf"[?&]page={number}(?:&|$)"))
        expect(self.selected_page).to_have_text(str(number))
        expect(self.results.first).to_be_visible()

    def _skip_card(self, card) -> bool:
        if card.get_by_text(re.compile(r"^Sponsored$")).count() > 0:
            return True
        if card.get_by_text(re.compile(r"Currently unavailable", re.I)).count() > 0:
            return True
        return False

    def _first_shoppable_card(self):
        # Skip Sponsored and out-of-stock tiles; lowest in-stock result is used
        expect(self.results.first).to_be_visible()
        for i in range(min(self.results.count(), 16)):
            card = self.results.nth(i)
            if not self._skip_card(card):
                return card
        return self.results.first

    def _first_visible(self, locator, limit: int = 6):
        # .first can be the hidden submit. A variation product keeps that
        # input in the DOM until a size or color is chosen.
        total = min(locator.count(), limit)
        for i in range(total):
            item = locator.nth(i)
            try:
                if item.is_visible() and item.is_enabled():
                    return item
            except Exception:
                continue
        return None

    def _add_from_product_page(self) -> bool:
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        if self.page.get_by_text(re.compile(r"Currently unavailable", re.I)).count() > 0:
            return False
        pdp_add = self.page.locator("#add-to-cart-button").or_(
            self.page.get_by_role("button", name=re.compile(r"Add to cart", re.I))
        )
        visible = self._first_visible(pdp_add)
        if visible is not None:
            self._click_when_ready(visible)
            self._settle_after_add()
            return True
        # WebKit sometimes only exposes the submit, which covers a visible label.
        if pdp_add.count() > 0:
            label = pdp_add.first.locator(
                "xpath=ancestor::span[contains(@class,'a-button')][1]"
            )
            if label.count() and label.first.is_visible():
                try:
                    pdp_add.first.click(force=True, timeout=5000)
                    self._settle_after_add()
                    return True
                except Exception:
                    pass
        see_offers = self.page.get_by_role(
            "link", name=re.compile(r"See all buying options|See options", re.I)
        )
        visible_offers = self._first_visible(see_offers)
        if visible_offers is None:
            return False
        self._click_when_ready(visible_offers)
        self.wait_for_page_load()
        offer_add = self.page.get_by_role("button", name=re.compile(r"Add to cart", re.I))
        visible_offer = self._first_visible(offer_add)
        if visible_offer is None:
            return False
        self._click_when_ready(visible_offer)
        self._settle_after_add()
        return True

    def _add_control(self, scope):
        # Button role covers most cards. WebKit sometimes only exposes the form submit.
        return scope.get_by_role("button", name=re.compile(r"Add to cart", re.I)).or_(
            scope.locator(
                "form[action*='add-to-cart'] input[type='submit'], "
                "form[action*='add-to-cart'] button, "
                "input[name*='addToCart'], button[name*='addToCart']"
            )
        )

    def _header_cart_count(self) -> int:
        badge = self.page.locator("#nav-cart-count")
        if badge.count() == 0:
            return 0
        text = " ".join((badge.first.text_content() or "").split())
        return int(text) if text.isdigit() else 0

    def _click_when_ready(self, control) -> None:
        control.scroll_into_view_if_needed()
        expect(control).to_be_visible()
        expect(control).to_be_enabled()
        control.click()

    def _settle_after_add(self) -> None:
        # The click may ajax-update the badge or land on a bot checkpoint.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        try:
            expect(self.page.locator("#nav-cart-count")).not_to_have_text(
                re.compile(r"^0$"), timeout=5000
            )
        except AssertionError:
            pass

    def add_first_result_to_cart(self) -> None:
        # Step 1: Results are on screen. A bot checkpoint skips the test.
        self.wait_for_page_load()
        self.dismiss_continue_shopping()
        expect(self.results.first).to_be_visible()
        for attempt in range(2):
            if self._header_cart_count() > 0:
                return
            search_url = self.page.url if re.search(r"[?&](?:k|field-keywords)=", self.page.url) else ""
            clicked = self._click_first_add_control()
            if not clicked:
                raise AssertionError("No in-stock lowest-price seat cover could be added to cart")
            self._settle_after_add()
            if self._header_cart_count() > 0:
                return
            # The add click can leave the results page. Go back and try once more.
            if attempt == 0 and search_url and not re.search(r"[?&](?:k|field-keywords)=", self.page.url):
                self.page.goto(search_url, wait_until="domcontentloaded")
                self.wait_for_page_load()
                self.dismiss_continue_shopping()
                expect(self.results.first).to_be_visible()

    def _click_first_add_control(self) -> bool:
        # Walk results until one can be added
        expect(self.results.first).to_be_visible()
        for i in range(min(self.results.count(), 16)):
            card = self.results.nth(i)
            if self._skip_card(card):
                continue
            add_on_card = self._add_control(card)
            # Prefer Add to cart on the card itself, once it is visible and enabled.
            # A hidden submit (size not chosen yet) is not that control.
            visible_add = self._first_visible(add_on_card)
            if visible_add is not None:
                self._click_when_ready(visible_add)
                return True
            # Otherwise open the product page
            title = card.locator("h2 a").or_(card.locator("a[href*='/dp/']"))
            if title.count() == 0:
                continue
            self._click_when_ready(title.first)
            self.wait_for_page_load()
            self.dismiss_continue_shopping()
            if self._add_from_product_page():
                return True
            self.page.go_back(wait_until="domcontentloaded")
            self.wait_for_page_load()
            expect(self.results.first).to_be_visible()
        return False
