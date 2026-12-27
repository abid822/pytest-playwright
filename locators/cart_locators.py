class CartLocators:
    # Header cart. The count stays 0 until something is added.
    HEADER_LINK = "#nav-cart"
    HEADER_COUNT = "#nav-cart-count"
    # A product row in the active cart. An empty cart has none.
    ACTIVE_ITEM = (
        "#sc-active-cart .sc-list-item, "
        "[data-name='Active Items'] .sc-list-item"
    )
    # Delete link on a cart line. Amazon also uses this after a quantity change.
    DELETE_INPUT = (
        "#sc-active-cart input[data-feature-id='item-delete-button'], "
        "#sc-active-cart input[value='Delete'], "
        "#sc-active-cart input[name^='submit.delete'], "
        "#sc-active-cart [data-action='delete-active'] input, "
        "#sc-active-cart .sc-action-delete input, "
        "#sc-active-cart .sc-action-delete-active input, "
        "[data-name='Active Items'] input[value='Delete'], "
        "[data-name='Active Items'] input[data-feature-id='item-delete-button']"
    )
    # Trash / decrement on the quantity stepper. Qty 1 shows a trash icon.
    DELETE_TRASH = (
        "#sc-active-cart button[data-a-selector='decrement'], "
        "#sc-active-cart button[data-action='a-stepper-decrement'], "
        "#sc-active-cart [data-a-selector='decrement'], "
        "[data-name='Active Items'] button[data-a-selector='decrement']"
    )
    # Plus on the modern quantity stepper.
    INCREMENT = (
        "button[data-a-selector='increment'], "
        "button[data-action='a-stepper-increment'], "
        "[data-a-selector='increment']"
    )
    # Visible quantity on the stepper or the classic dropdown prompt.
    QUANTITY_VALUE = (
        "[data-a-selector='value'], "
        "[data-action='a-stepper-value'], "
        ".a-dropdown-prompt, "
        "span.sc-product-quantity, "
        ".sc-action-quantity .a-dropdown-prompt"
    )
    # Classic cart quantity dropdown.
    QUANTITY_SELECT = (
        "select[name='quantity'], "
        "select[name^='quantity'], "
        "select.sc-quantity-textfield, "
        "#quantity"
    )
    # Active-cart subtotal, e.g. "Subtotal (2 items):".
    SUBTOTAL_LABEL = (
        "#sc-subtotal-label-activecart, "
        "#sc-subtotal-label-buybox, "
        "#sc-subtotal-label-activecart .sc-subtotal, "
        "[data-name='Subtotals'] #sc-subtotal-label-activecart"
    )
    # Save for later on an active cart line.
    SAVE_FOR_LATER = (
        "#sc-active-cart input[value='Save for later'], "
        "#sc-active-cart input[name^='submit.save-for-later'], "
        "#sc-active-cart [data-action='save-for-later'] input, "
        "#sc-active-cart .sc-action-save-for-later input, "
        "#sc-active-cart button:has-text('Save for later'), "
        "[data-name='Active Items'] input[value='Save for later'], "
        "[data-name='Active Items'] input[name^='submit.save-for-later'], "
        "[data-name='Active Items'] button:has-text('Save for later')"
    )
    # A product row in Saved for later. The active cart is a separate list.
    SAVED_ITEM = (
        "#sc-saved-cart .sc-list-item, "
        "#sc-saved-cart-list .sc-list-item, "
        "[data-name='Saved Items'] .sc-list-item, "
        "#sc-saved-cart [data-asin], "
        "#sc-saved-cart-list [data-asin]"
    )
    # Saved for later heading on the cart page.
    SAVED_HEADING = (
        "#sc-saved-cart-caption, "
        "#sc-saved-cart h1, "
        "#sc-saved-cart h2, "
        "#sc-saved-cart h3, "
        "[data-name='Saved Items'] h1, "
        "[data-name='Saved Items'] h2, "
        "[data-name='Saved Items'] h3"
    )
    # Move to cart on a saved line. The modern cart uses a button.
    MOVE_TO_CART = (
        "#sc-saved-cart input[value='Move to cart'], "
        "#sc-saved-cart input[name^='submit.move-to-cart'], "
        "#sc-saved-cart [data-action='move-to-cart'] input, "
        "#sc-saved-cart .sc-action-move-to-cart input, "
        "#sc-saved-cart button:has-text('Move to cart'), "
        "[data-name='Saved Items'] input[value='Move to cart'], "
        "[data-name='Saved Items'] input[name^='submit.move-to-cart'], "
        "[data-name='Saved Items'] button:has-text('Move to cart')"
    )
