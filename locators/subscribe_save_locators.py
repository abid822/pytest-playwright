class SubscribeSaveLocators:
    URL = "https://www.amazon.com/b?node=5856181011"
    # Shop by Category tile. The overlay link's aria-label is the category
    # name, and the href stays inside the Subscribe & Save node.
    CATEGORY_LINK = "a[href*='5856181011'][aria-label='{}']"
    # Screen-reader price on a Subscribe & Save search card.
    PRODUCT_PRICE = ".a-price .a-offscreen"
