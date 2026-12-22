class HomeLocators:
    URL = "https://www.amazon.com/"
    # Bot check Amazon shows before the storefront on a fresh session
    CONTINUE_SHOPPING_BUTTON = "form[action*='validateCaptcha'] button"


class SearchLocators:
    # Desktop uses the first id. Mobile web uses the second.
    SEARCH_INPUT = "#twotabsearchtextbox, #nav-search-keywords"
    SEARCH_BUTTON = (
        "#nav-search-submit-button, "
        "#nav-search-form .nav-search-submit input[type='submit']"
    )
    PRODUCT_CARDS = "div[data-component-type='s-search-result']"  # one result row
    PRICE_WHOLE = ".a-price-whole"
    ADD_TO_CART_BUTTON = "button:has-text('Add to cart')"
    SORT_SELECT = "#s-result-sort-select"  # Featured / Price: Low to High
    # Visible Sort by button beside the hidden native select.
    SORT_BUTTON = "xpath=following-sibling::span[contains(@class,'a-button')][1]"
    # Current choice shown on that button ("Featured", "Avg. Customer Review", ...).
    SORT_PROMPT = (
        "xpath=following-sibling::span[contains(@class,'a-button')][1]"
        "//span[contains(@class,'a-button-text')]"
    )
    # Options in the open Sort by popover.
    SORT_POPOVER_LINK = ".a-popover a.a-dropdown-link, a.a-dropdown-link"
    RESULT_TITLE = "h2"  # product title inside a result card
    # aria-label is "Go to page 2", "Go to page 3", ...
    PAGINATION_PAGE_LINK = "a.s-pagination-item[aria-label='Go to page {}']"
    PAGINATION_SELECTED = "span.s-pagination-selected"  # current page number
    # Empty search. The h2 has no class; the message sits on this span.
    NO_RESULTS_HEADING = "h2 span.a-size-medium.a-color-base.a-text-normal"
    # "Try checking your spelling or use more general terms"
    NO_RESULTS_HINT = "div.a-row.a-size-base.a-color-base"
    # Left nav. "4 Stars & Up" is a link. Its accessible name starts with
    # Apply, then Remove once that refinement is selected.
    REFINEMENTS = "#s-refinements"
    # "4.6 out of 5 stars" on a result card.
    RESULT_RATING = "span.a-icon-alt"
    # Dropdown under the search box. Keyword rows use this class.
    # Discover pills (Laser, Optical, ...) use a different one.
    SUGGESTIONS = "#nav-flyout-searchAjax"
    SUGGESTION_KEYWORD = "div.s-suggestion.s-suggestion-ellipsis-direction"
    # Header department list next to the search box. "All" is the default.
    # Books is search-alias=stripbooks. The short label sits beside the select.
    DEPARTMENT_SELECT = "#searchDropdownBox"
    DEPARTMENT_LABEL = "#nav-search-label-id"
    # Left nav Brands refinement. Brand links apply or remove a p_89 / p_123 filter.
    BRANDS_REFINEMENTS = "#brandsRefinements"
    BRAND_FILTER_LINK = "#brandsRefinements a.s-navigation-item"
    # Shown in the Brands section after a brand is selected.
    BRAND_CLEAR_LINK = "#brandsRefinements a.s-navigation-clear-link"


class LanguageLocators:
    # Header "EN" control. The id is on a wrapper div; the link is inside it.
    HEADER_CONTROL = "#icp-nav-flyout"
    ENGLISH_RADIO = "input[name='lop'][value='en_US']"
    SPANISH_RADIO = "input[name='lop'][value='es_US']"
