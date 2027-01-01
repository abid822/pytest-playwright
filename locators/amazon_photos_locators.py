class AmazonPhotosLocators:
    # /photos redirects signed-out visitors to the Amazon Photos browse node.
    URL = "https://www.amazon.com/photos"
    # Store mark in the Amazon Photos strip.
    STORE_LOGO = "img.nav-menu-logo, img[alt*='Amazon Photos']"
    # Header department label on the Photos store.
    SEARCH_LABEL = "#nav-search-label-id"
    # Photos strip and hero calls to action. Header Sign in is a different control.
    PHOTOS_CTA = "a[href*='/photos'][href*='sf=1']"
