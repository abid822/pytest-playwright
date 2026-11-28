class GardenLocators:
    URL = "https://www.amazon.com/Patio-Lawn-Garden/b?node=2972638011"
    # Shop by category tiles: Garden tools, Grills, Outdoor storage, ...
    CATEGORY_LINK = "a[href*='GardenSTC']"
    # Screen-reader price on a category product card.
    PRODUCT_PRICE = ".a-price .a-offscreen"
