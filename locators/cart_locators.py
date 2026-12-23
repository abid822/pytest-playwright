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
