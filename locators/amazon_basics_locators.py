class AmazonBasicsLocators:
    # /amazonbasics redirects to the Amazon Basics brand store.
    URL = "https://www.amazon.com/amazonbasics"
    # Brand mark in the store header. Alt text is "Amazon Basics home page".
    BRAND_LOGO = 'img[alt*="Amazon Basics"]'
    # Store header area that holds the logo and category links.
    STORE_NAV = "#nav-area, .stores-container, #header.stores-row"
    # Category links inside the brand store (HOME, KITCHEN, ELECTRONICS, ...).
    CATEGORY_LINK = "#nav-area a[href*='/stores/page/'], .stores-container a[href*='/stores/page/']"
    # A product tile on the store. Specific ASINs rotate.
    PRODUCT_TILE = "a[href*='/dp/']"
