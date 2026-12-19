class MostWishedForLocators:
    URL = "https://www.amazon.com/gp/most-wished-for/"
    BOOKS_URL = "https://www.amazon.com/gp/most-wished-for/books/"
    BANNER = "#zg_banner_text"  # "Amazon Most Wished For"
    DEPARTMENT_COLUMN = "#zg-left-col"  # department list on the landing page
    DEPARTMENT_SCOPE = "#nav-search-label-id"  # selected department in the header
    PRODUCT_LINK = "a[href*='/dp/']"
    # Shown when a department list has no ranked products.
    EMPTY_NOTICE = "text=/no most wished for items available in this category/i"
