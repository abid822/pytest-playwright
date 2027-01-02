class AmazonSecondChanceLocators:
    # /amazonsecondchance redirects to the Second Chance browse node.
    URL = "https://www.amazon.com/amazonsecondchance"
    # Hero heading on the Second Chance landing.
    STORE_HEADING = "h1, h2, h3"
    # Header department label on the Second Chance store.
    SEARCH_LABEL = "#nav-search-label-id"
    # Trade-in tile. The card href is the recycle-and-trade-in category.
    TRADE_IN_LINK = (
        "a[href*='recycleAndTradeInItems'], a[href*='tradein' i], "
        "a[href*='trade-in' i], a[aria-label*='Trade In' i]"
    )
    # Pre-owned tile. That category lists Amazon Renewed and Amazon Resale.
    PREOWNED_LINK = "a[href*='node=70676465011']"
    # Direct Renewed or Resale / Warehouse links when the landing shows them.
    RENEWED_LINK = "a[href*='12653393011'], a[href*='renewed' i]"
    RESALE_LINK = (
        "a[href*='10158976011'], a[href*='warehouse' i], a[href*='resale' i]"
    )
