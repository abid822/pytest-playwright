class LuxuryLocators:
    URL = "https://www.amazon.com/luxurystores"
    # Desktop subnav under Luxury Stores: Women, Men, Beauty, Home, ...
    CATEGORY_LINK = "[class*='luxury-subnav'] a.a-link-normal"
    # Screen-reader price on a Luxury product card.
    PRODUCT_PRICE = ".a-price .a-offscreen"
