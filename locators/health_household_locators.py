class HealthHouseholdLocators:
    URL = (
        "https://www.amazon.com/health-personal-care-nutrition-fitness/b?node=3760901"
    )
    # Browse Aisles cards: Cleaning Supplies, Laundry, Dishwashing, ...
    AISLE_LINK = "a.sl-sobe-carousel-sub-card-link"
    # Screen-reader price on an aisle product card.
    PRODUCT_PRICE = ".a-price .a-offscreen"
