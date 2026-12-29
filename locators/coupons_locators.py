class CouponsLocators:
    # /coupons currently redirects to the Coupons collection on Today's Deals
    # or a seasonal event page.
    URL = "https://www.amazon.com/coupons"
    # Desktop uses filter-bubble-*. Mobile web uses bubble-*.
    COUPONS_FILTER = (
        "[data-testid='filter-bubble-deals-collection-coupons'], "
        "[data-testid='bubble-deals-collection-coupons'], "
        "[data-testid*='coupon']"
    )
    # Classic coupon tiles, plus the deal card and grid Amazon uses now.
    COUPON_CARD = (
        "[data-testid='product-card'], "
        "[data-testid='discount-asin-grid'], "
        "[data-testid*='coupon-card'], "
        ".coupon, .coupon-tile, #coupon-list, "
        "[class*='CouponExperienceBadge']"
    )
    CATEGORY_FILTER = (
        "[data-testid^='filter-bubble-'], "
        "[data-testid^='bubble-'], "
        "[data-testid^='filter-departments-']"
    )
