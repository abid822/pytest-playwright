class CartLocators:
    # Header cart. The count stays 0 until something is added.
    HEADER_LINK = "#nav-cart"
    HEADER_COUNT = "#nav-cart-count"
    # A product row in the active cart. An empty cart has none.
    ACTIVE_ITEM = (
        "#sc-active-cart .sc-list-item, "
        "[data-name='Active Items'] .sc-list-item"
    )
