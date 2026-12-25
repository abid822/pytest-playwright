class ProductLocators:
    # Title link on a search card. The anchor wraps the heading.
    RESULT_LINK = "a[href*='/dp/']"
    TITLE = "#productTitle"
    # Current price in the desktop buy box. The unit price is a later node.
    PRICE = (
        "#corePrice_feature_div .a-offscreen, "
        "#corePriceDisplay_desktop_feature_div .priceToPay .a-offscreen"
    )
    ADD_TO_CART = "#add-to-cart-button"
    # Form submit when the labeled button is covered or not yet painted.
    ADD_TO_CART_SUBMIT = (
        "#add-to-cart-button, "
        "input[name='submit.add-to-cart'], "
        "#add-to-cart-button-ubb, "
        "#submit.add-to-cart"
    )
    # Side sheet, attach overlay, or the attach warranty page after Add to cart.
    PROTECTION_DISMISS = (
        "#attachSiNoCoverage, "
        "#attachSiNoCoverage-announce, "
        "#attach-close_sideSheet-link, "
        "input[aria-labelledby='attachSiNoCoverage-announce'], "
        "#siNoCoverage, "
        "[data-action='a-popover-close']"
    )
    # Confirmation heading on the side sheet or the cart / smart-wagon page.
    ADDED_TO_CART = (
        "#sw-atc-details-single-container, "
        "#NATC_SMART_WAGON_CONF_MSG_SUCCESS, "
        "#huc-v2-order-row-confirm-text, "
        "#sw-atc-confirmation, "
        "#attach-added-to-cart-message, "
        "#attachDisplayAddBaseAlert, "
        "#hlb-subcart, "
        "#sc-active-cart"
    )
