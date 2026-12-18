class MoversAndShakersLocators:
    URL = "https://www.amazon.com/gp/movers-and-shakers/"
    ELECTRONICS_URL = "https://www.amazon.com/gp/movers-and-shakers/electronics/"
    BANNER = "#zg_banner_text"  # "Amazon Movers & Shakers"
    DEPARTMENT_COLUMN = "#zg-left-col"  # department list on the landing page
    DEPARTMENT_SCOPE = "#nav-search-label-id"  # selected department in the header
    PRODUCT_LINK = "a[href*='/dp/']"
    # Shown when a department list has no ranked products.
    EMPTY_NOTICE = "text=/no movers and shakers available in this category/i"
