"""Self-contained, human-readable HTML report for Amazon UI tests."""

from __future__ import annotations

import html
import inspect
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

STORIES: dict[str, dict[str, str]] = {
    "test_add_2023_tesla_model_3_to_garage": {
        "title": "Tesla garage and cheapest seat covers",
        "why": "Adds a 2023 Tesla Model 3 to Your Garage, searches seat covers, sorts low to high, adds an in-stock item, then opens the cart and screenshots it.",
    },
    "test_add_cheap_cable_to_cart": {
        "title": "Cheap USB-C cable in the cart",
        "why": "Searches for a USB-C charging cable and confirms the header cart is no longer empty.",
    },
    "test_header_cart_opens_an_empty_cart": {
        "title": "Header cart opens an empty cart",
        "why": "Opens the header cart on a fresh session and checks that the cart is empty.",
    },
    "test_logo_returns_to_home": {
        "title": "Header logo returns to home",
        "why": "Opens a page that is not home, clicks the header logo, and checks the home search box.",
    },
    "test_nav_container": {
        "title": "Top navigation is on the page",
        "why": "Opens Amazon home and checks that the header tab strip is visible with more than a few links.",
    },
    "test_nav_hamburger": {
        "title": "All menu list and scrollbar",
        "why": "Opens the hamburger menu, checks the core departments are still there, then drags the scrollbar so Sign in comes into view.",
    },
    "test_nav_tabs": {
        "title": "Core store tabs",
        "why": "Confirms Best Sellers, the deals tab, Prime, and Sell are in the top nav. The deals tab may be a seasonal event.",
    },
    "test_invalid_login": {
        "title": "Bad email is rejected",
        "why": "Opens sign-in, submits an email with no @, and expects the error plus helper links.",
    },
    "test_invalid_credentials": {
        "title": "Fake username and password are rejected",
        "why": "Opens sign-in with one fake pair. A password field must reject that password. An unknown email must show that same email on the create-account page.",
    },
    "test_login_form_visual": {
        "title": "Sign-in form still looks the same",
        "why": "Compares the live sign-in card to the baseline screenshot. The email box is masked because its focus ring changes. A fail means Amazon changed the layout.",
    },
    "test_search_results_second_page_lists_different_products": {
        "title": "Search page 2 is a new set of products",
        "why": "Searches hardcover notebooks, notes page 1 titles, opens page 2, and checks the products changed.",
    },
    "test_search_with_no_matches_shows_an_empty_state": {
        "title": "A search with no matches shows an empty state",
        "why": "Searches for a query that matches nothing and checks the empty-state message, with no product cards.",
    },
    "test_search_four_stars_and_up_keeps_highly_rated_results": {
        "title": "4 Stars & Up keeps highly rated results",
        "why": "Searches for a water bottle, applies 4 Stars & Up, and checks the filter stays selected with ratings of 4 or higher.",
    },
    "test_search_sort_price_low_to_high": {
        "title": "Search sorts by Price: Low to High",
        "why": "Searches for a USB-C cable, chooses Price: Low to High, and checks the sort stays selected with results still listed.",
    },
    "test_search_suggestions_open_a_matching_result": {
        "title": "Search suggestions open a matching result",
        "why": "Types a search prefix, checks the suggestion list, and opens one suggestion.",
    },
    "test_search_books_department_keeps_book_results": {
        "title": "Books department search stays in Books",
        "why": "Opens the header department list, checks the core departments, and searches Books so the results stay in Books.",
    },
    "test_footer_back_to_top_returns_to_the_header": {
        "title": "Footer Back to top returns to the header",
        "why": "Opens Amazon home. The four-column footer is checked, then Back to top. The shorter legal card is checked when Amazon serves that footer instead.",
    },
    "test_language_settings_keep_english_and_offer_spanish": {
        "title": "Language settings offer English and Spanish",
        "why": "Opens the header language control and checks that English is selected, Spanish is available, and the choice is not saved.",
    },
    "test_deliver_to_offers_a_zip_code_and_other_countries": {
        "title": "Deliver to offers a ZIP code",
        "why": "Opens Deliver to from the header and checks the ZIP field and ship-outside countries. The location is left unchanged.",
    },
    "test_best_sellers_electronics_shows_number_one": {
        "title": "Best Sellers Electronics has a #1 product",
        "why": "Opens Best Sellers, checks core departments, and opens Electronics to see the ranked #1 product.",
    },
    "test_customer_service_shipping_topic_lists_articles": {
        "title": "Customer Service shipping help",
        "why": "Opens Customer Service, checks the help search and core topics, then opens Shipping and Delivery and checks the articles.",
    },
    "test_todays_deals_electronics_lists_priced_products": {
        "title": "Today's Deals Electronics lists priced products",
        "why": "Opens Today's Deals or the seasonal event page, checks the core filters, and opens Electronics to see priced deal cards.",
    },
    "test_baby_registry_offers_find_by_name": {
        "title": "Baby Registry can be found by name",
        "why": "Opens Registry, checks Baby, Wedding, and Gift List, then opens Baby Registry to see the find-by-name search.",
    },
    "test_new_releases_electronics_shows_number_one": {
        "title": "New Releases Electronics has a #1 product",
        "why": "Opens New Releases, checks core departments, and opens Electronics to see the ranked #1 product.",
    },
    "test_gift_cards_birthday_egift_shows_a_price": {
        "title": "Birthday eGift card shows a price",
        "why": "Opens Gift Cards, checks the shop sections, and opens a Birthday eGift card that shows a price.",
    },
    "test_sell_page_shows_priced_selling_plans": {
        "title": "Sell page lists priced selling plans",
        "why": "Opens Sell on Amazon, checks the account steps, and opens selling plans to see Individual and Professional prices.",
    },
    "test_find_a_gift_birthday_shows_a_price": {
        "title": "Find a Gift birthday list shows a price",
        "why": "Opens Find a Gift, checks the shop sections, and opens Birthdays to see a gift with a price.",
    },
    "test_amazon_home_kitchen_shows_a_price": {
        "title": "Amazon Home Kitchen shows a price",
        "why": "Opens Amazon Home, checks the store categories, and opens Kitchen & Dining to see a price.",
    },
    "test_books_literature_shows_a_price": {
        "title": "Books Literature & Fiction shows a price",
        "why": "Opens Books, checks the store sections, and opens Literature & Fiction to see a book with a price.",
    },
    "test_beauty_makeup_shows_a_price": {
        "title": "Beauty Makeup shows a price",
        "why": "Opens Beauty, checks the store categories, and opens Makeup to see a price.",
    },
    "test_electronics_headphones_shows_a_price": {
        "title": "Electronics Headphones shows a price",
        "why": "Opens Electronics, checks the store categories, and opens Headphones to see a price.",
    },
    "test_baby_strollers_shows_a_price": {
        "title": "Baby Strollers shows a price",
        "why": "Opens Baby, checks the store categories, and opens Strollers to see a price.",
    },
    "test_sports_cycling_shows_a_price": {
        "title": "Sports & Outdoors Cycling shows a price",
        "why": "Opens Sports & Outdoors, checks the store categories, and opens Cycling to see a price.",
    },
    "test_video_games_digital_shows_a_price": {
        "title": "Video Games Digital Games shows a price",
        "why": "Opens Video Games, checks the store categories, and opens Digital Games to see a price.",
    },
    "test_pet_supplies_dogs_shows_a_price": {
        "title": "Pet Supplies Dogs shows a price",
        "why": "Opens Pet Supplies, checks the store categories, and opens Dogs to see a price.",
    },
    "test_tools_power_hand_tools_shows_a_price": {
        "title": "Tools & Home Improvement Power & Hand Tools shows a price",
        "why": "Opens Tools & Home Improvement, checks the store categories, and opens Power & Hand Tools to see a price.",
    },
    "test_appliances_dishwashers_shows_a_price": {
        "title": "Appliances Dishwashers shows a price",
        "why": "Opens Appliances, checks the store categories, and opens Dishwashers to see a price.",
    },
    "test_camera_photo_camcorders_shows_a_price": {
        "title": "Camera & Photo Camcorders shows a price",
        "why": "Opens Camera & Photo, checks the store categories, and opens Camcorders to see a price.",
    },
    "test_software_for_students_shows_a_price": {
        "title": "Software for Students shows a price",
        "why": "Opens Software, checks the store categories, and opens Software for Students to see a price.",
    },
    "test_computers_laptops_shows_a_price": {
        "title": "Computers Laptops shows a price",
        "why": "Opens Computers, checks the store categories, and opens Laptops to see a price.",
    },
    "test_arts_crafts_fabric_shows_a_price": {
        "title": "Arts, Crafts & Sewing Fabric shows a price",
        "why": "Opens Arts, Crafts & Sewing, checks the store categories, and opens Fabric to see a price.",
    },
    "test_musical_instruments_amplifiers_shows_a_price": {
        "title": "Musical Instruments Amplifiers & Effects shows a price",
        "why": "Opens Musical Instruments, checks the store categories, and opens Amplifiers & Effects to see a price.",
    },
    "test_haul_women_shows_a_price": {
        "title": "Amazon Haul Women shows a price",
        "why": "Opens Amazon Haul, checks the store categories, and opens Women to see a price.",
    },
    "test_office_products_school_supplies_shows_a_price": {
        "title": "Office Products School Supplies shows a price",
        "why": "Opens Office Products, checks the store categories, and opens School Supplies to see a price.",
    },
    "test_clothing_luggage_shows_a_price": {
        "title": "Clothing Luggage shows a price",
        "why": "Opens Clothing, Shoes & Jewelry, checks the store categories, and opens Luggage to see a price.",
    },
    "test_smart_home_cameras_shows_a_price": {
        "title": "Smart Home Cameras shows a price",
        "why": "Opens Smart Home, checks the store categories, and opens Cameras to see a price.",
    },
    "test_industrial_food_service_shows_a_price": {
        "title": "Industrial & Scientific Food Service shows a price",
        "why": "Opens Industrial & Scientific, checks the store categories, and opens Food Service to see a price.",
    },
    "test_movies_tv_bluray_shows_a_price": {
        "title": "Movies & TV Blu-ray shows a price",
        "why": "Opens Movies & TV, checks the store categories, and opens Blu-ray to see a price.",
    },
    "test_toys_character_store_shows_a_price": {
        "title": "Toys & Games Character store shows a price",
        "why": "Opens Toys & Games, checks the store categories, and opens Shop Toys by Character to see a price.",
    },
    "test_collectibles_coins_shows_a_price": {
        "title": "Collectibles & Fine Art Collectible Coins shows a price",
        "why": "Opens Collectibles & Fine Art, checks the store categories, and opens Collectible Coins to see a price.",
    },
    "test_audible_deals_shows_a_price": {
        "title": "Audible Audiobook Deals shows a price",
        "why": "Opens Audible, checks the store categories, and opens Audiobook Deals to see a price.",
    },
    "test_cell_phones_category_shows_a_price": {
        "title": "Cell Phones shows a price",
        "why": "Opens Cell Phones & Accessories, checks the store categories, and opens Cell Phones to see a price.",
    },
    "test_apps_fire_tablet_shows_a_price": {
        "title": "Apps & Games Fire Tablet Apps shows a price",
        "why": "Opens Apps & Games, checks the store categories, and opens Fire Tablet Apps to see a price.",
    },
    "test_prime_video_storefront_shows_a_title": {
        "title": "Prime Video storefront shows a title",
        "why": "Opens Prime Video, checks that a carousel is listed, and checks that a title card is showing.",
    },
    "test_renewed_product_shows_a_price": {
        "title": "Amazon Renewed product shows a price",
        "why": "Opens Amazon Renewed, checks the store sections, and checks that a refurbished product shows a price.",
    },
    "test_cds_vinyl_rock_shows_a_price": {
        "title": "CDs & Vinyl Rock shows a price",
        "why": "Opens CDs & Vinyl, checks the store genres, and opens Rock to see a price.",
    },
    "test_amazon_custom_jewelry_shows_a_price": {
        "title": "Amazon Custom Jewelry shows a price",
        "why": "Opens Amazon Custom, checks the store categories, and opens Jewelry to see a price.",
    },
    "test_handmade_jewelry_shows_a_price": {
        "title": "Handmade Jewelry shows a price",
        "why": "Opens Handmade, checks the shop categories, and opens Jewelry to see a price.",
    },
    "test_pharmacy_rxpass_shows_a_monthly_price": {
        "title": "Amazon Pharmacy RxPass shows a monthly price",
        "why": "Opens Amazon Pharmacy, checks the pharmacy sections, and opens RxPass to see the monthly price.",
    },
    "test_grocery_product_shows_a_price": {
        "title": "Grocery product shows a price",
        "why": "Opens Grocery, checks the store aisles, and checks that a product shows a price.",
    },
    "test_amazon_devices_kindle_shows_a_price": {
        "title": "Amazon Devices Kindle shows a price",
        "why": "Opens Amazon Devices, checks the store sections, and opens Kindle to see a price.",
    },
    "test_garden_outdoor_storage_shows_a_price": {
        "title": "Patio, Lawn & Garden Outdoor storage shows a price",
        "why": "Opens Patio, Lawn & Garden, checks the store categories, and opens Outdoor storage to see a price.",
    },
    "test_health_household_laundry_shows_a_price": {
        "title": "Health & Household Laundry shows a price",
        "why": "Opens Health & Household, checks the store aisles, and opens Laundry to see a price.",
    },
    "test_televisions_streaming_player_shows_a_price": {
        "title": "Televisions Streaming Media Players shows a price",
        "why": "Opens Televisions, checks the store categories, and opens Streaming Media Players to see a price.",
    },
    "test_outlet_kitchen_shows_a_price": {
        "title": "Amazon Outlet Kitchen shows a price",
        "why": "Opens Amazon Outlet, checks the store departments, and opens Kitchen to see a price.",
    },
    "test_subscribe_save_grocery_shows_a_price": {
        "title": "Subscribe & Save Grocery shows a price",
        "why": "Opens Subscribe & Save, checks the store categories, and opens Grocery to see a price.",
    },
    "test_prime_monthly_plan_shows_a_price": {
        "title": "Amazon Prime monthly plan shows a price",
        "why": "Opens Amazon Prime, checks the core benefits, and checks that the monthly plan shows a price.",
    },
    "test_amazon_resale_open_box_shows_a_price": {
        "title": "Amazon Resale open-box product shows a price",
        "why": "Opens Amazon Resale, checks the open-box sections, and checks that a product shows a price.",
    },
    "test_trade_in_device_shows_a_price": {
        "title": "Amazon Trade-In device shows a price",
        "why": "Opens Amazon Trade-In, checks the program steps, and checks that a device shows a price.",
    },
    "test_amazon_kids_device_shows_a_price": {
        "title": "Amazon Kids device shows a price",
        "why": "Opens Amazon Kids, checks the age groups, and checks that a device shows a price.",
    },
    "test_alexa_skill_shows_a_price": {
        "title": "Alexa Skill shows a price",
        "why": "Opens Alexa Skills, checks the skill sections, and checks that a skill shows a price.",
    },
    "test_search_result_shows_title_price_and_add_to_cart": {
        "title": "Product page shows a title, price, and Add to cart",
        "why": "Searches for batteries, opens the first result, and checks the title, price, and Add to cart.",
    },
}

MARKER_LABELS = {
    "smoke": "Critical path",
    "login": "Sign-in",
    "login_visual": "Sign-in screenshot",
    "cart": "Cart",
    "logo": "Logo",
    "tabs": "Navigation",
    "automotive": "Automotive",
    "search": "Search",
    "footer": "Footer",
    "language": "Language",
    "location": "Deliver to",
    "bestsellers": "Best Sellers",
    "help": "Customer Service",
    "deals": "Today's Deals",
    "registry": "Registry",
    "new_releases": "New Releases",
    "gift_cards": "Gift Cards",
    "sell": "Sell",
    "find_a_gift": "Find a Gift",
    "amazon_home": "Amazon Home",
    "books": "Books",
    "beauty": "Beauty",
    "electronics": "Electronics",
    "baby": "Baby",
    "sports": "Sports & Outdoors",
    "video_games": "Video Games",
    "pet_supplies": "Pet Supplies",
    "product": "Product",
    "tools": "Tools & Home Improvement",
    "appliances": "Appliances",
    "camera_photo": "Camera & Photo",
    "computers": "Computers",
    "software": "Software",
    "arts_crafts": "Arts, Crafts & Sewing",
    "musical_instruments": "Musical Instruments",
    "haul": "Amazon Haul",
    "office_products": "Office Products",
    "clothing": "Clothing, Shoes & Jewelry",
    "smart_home": "Smart Home",
    "industrial": "Industrial & Scientific",
    "movies_tv": "Movies & TV",
    "toys": "Toys & Games",
    "collectibles": "Collectibles & Fine Art",
    "audible": "Audible",
    "cell_phones": "Cell Phones & Accessories",
    "apps": "Apps & Games",
    "prime_video": "Prime Video",
    "renewed": "Amazon Renewed",
    "cds_vinyl": "CDs & Vinyl",
    "amazon_custom": "Amazon Custom",
    "handmade": "Handmade",
    "pharmacy": "Amazon Pharmacy",
    "grocery": "Grocery",
    "garden": "Patio, Lawn & Garden",
    "health_household": "Health & Household",
    "amazon_devices": "Amazon Devices",
    "amazon_kids": "Amazon Kids",
    "televisions": "Televisions",
    "outlet": "Amazon Outlet",
    "subscribe_save": "Subscribe & Save",
    "prime": "Amazon Prime",
    "resale": "Amazon Resale",
    "trade_in": "Amazon Trade-In",
    "alexa_skills": "Alexa Skills",
    "ci_skip": "Skipped in CI",
    "chromium_only": "Chromium baseline",
    "desktop_only": "Desktop only",
}


@dataclass
class TestRecord:
    nodeid: str
    name: str
    title: str
    why: str
    steps: list[str]
    markers: list[str]
    outcome: str
    duration_s: float
    stdout: str = ""
    error: str = ""
    screenshot_b64: str = ""
    file_name: str = ""


@dataclass
class ReportCollector:
    records: list[TestRecord] = field(default_factory=list)
    started: datetime = field(default_factory=datetime.now)

    def add(self, record: TestRecord) -> None:
        self.records.append(record)


def human_title(name: str) -> str:
    base = name.split("[", 1)[0]
    story = STORIES.get(name) or STORIES.get(base)
    if story:
        return story["title"]
    label = name[5:] if name.startswith("test_") else name
    return label.replace("_", " ").capitalize()


def story_why(item) -> str:
    doc = (item.obj.__doc__ or "").strip()
    if doc:
        return " ".join(doc.split())
    story = STORIES.get(item.name)
    if story:
        return story["why"]
    return "Automated browser check against live Amazon."


def steps_from_item(item) -> list[str]:
    try:
        source = inspect.getsource(item.obj)
    except OSError:
        return []
    steps: list[str] = []
    for line in source.splitlines():
        stripped = line.strip()
        match = re.match(r"#\s*(Step\s+\d+\s*:.*)", stripped, re.I)
        if match:
            steps.append(match.group(1).strip())
    return steps


def marker_labels(item) -> list[str]:
    labels = []
    for mark in item.iter_markers():
        if mark.name in {"parametrize", "usefixtures", "filterwarnings"}:
            continue
        labels.append(MARKER_LABELS.get(mark.name, mark.name.replace("_", " ").title()))
    # unique, keep order
    seen: set[str] = set()
    out: list[str] = []
    for label in labels:
        if label not in seen:
            seen.add(label)
            out.append(label)
    return out


def readable_error(longrepr) -> str:
    if not longrepr:
        return ""
    text = str(longrepr)
    if "Continue shopping" in text:
        return (
            "Amazon showed a Continue shopping checkpoint instead of the real homepage "
            "(common bot/captcha wall). Retry the run in headed Chrome."
        )
    if "No organic search results found" in text:
        return "Search results loaded, but no non-sponsored product titles could be read."
    if "Visual mismatch" in text:
        match = re.search(r"Visual mismatch: .*", text)
        return match.group(0) if match else "The sign-in form no longer matches the baseline screenshot."
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        stripped = line.lstrip("E ").strip()
        if stripped.startswith(("AssertionError", "TimeoutError", "playwright.", "Error")):
            return stripped[:800]
    return (lines[-1] if lines else text)[:800]


def write_report(collector: ReportCollector, path: Path, *, browser: str = "") -> None:
    path.parent.mkdir(exist_ok=True)
    records = collector.records
    passed = sum(1 for r in records if r.outcome == "passed")
    failed = sum(1 for r in records if r.outcome == "failed")
    skipped = sum(1 for r in records if r.outcome == "skipped")
    other = len(records) - passed - failed - skipped
    duration = sum(r.duration_s for r in records)
    ended = datetime.now()
    pass_pct = round(100 * passed / len(records)) if records else 0

    cards = "\n".join(_test_card(r, i) for i, r in enumerate(records, start=1))
    html_doc = _TEMPLATE.format(
        generated=ended.strftime("%b %d, %Y · %I:%M %p"),
        started=collector.started.strftime("%I:%M %p"),
        total=len(records),
        passed=passed,
        failed=failed,
        skipped=skipped,
        other=other,
        duration=f"{duration:.1f}s",
        pass_pct=pass_pct,
        cards=cards or '<p class="empty">No tests ran.</p>',
        fail_hidden="hidden" if failed == 0 else "",
        browser=html.escape(browser or "chromium"),
    )
    path.write_text(html_doc, encoding="utf-8")


def _test_card(record: TestRecord, index: int) -> str:
    outcome = record.outcome
    status_label = {
        "passed": "Passed",
        "failed": "Failed",
        "skipped": "Skipped",
    }.get(outcome, outcome.title())
    steps = "".join(f"<li>{html.escape(step)}</li>" for step in record.steps) or "<li>No numbered steps in this test.</li>"
    markers = "".join(f'<span class="chip">{html.escape(m)}</span>' for m in record.markers)
    error = ""
    if record.error:
        error = f'<div class="error"><h4>What went wrong</h4><pre>{html.escape(record.error)}</pre></div>'
    shot = ""
    if record.screenshot_b64:
        shot = (
            f'<figure class="shot">'
            f'<img src="data:image/png;base64,{record.screenshot_b64}" alt="Browser at failure"/>'
            f"<figcaption>What the browser showed when this failed</figcaption>"
            f"</figure>"
        )
    log = ""
    if record.stdout.strip():
        log = f'<details class="log"><summary>Test log</summary><pre>{html.escape(record.stdout.strip())}</pre></details>'
    return f"""
<article class="card" data-status="{html.escape(outcome)}">
  <header>
    <span class="index">#{index}</span>
    <span class="badge {html.escape(outcome)}">{html.escape(status_label)}</span>
    <h2>{html.escape(record.title)}</h2>
  </header>
  <p class="why">{html.escape(record.why)}</p>
  <div class="meta">
    {markers}
    <span class="chip quiet">{record.duration_s:.1f}s</span>
    <span class="chip quiet">{html.escape(record.file_name)}</span>
  </div>
  <h3>What we checked</h3>
  <ol class="steps">{steps}</ol>
  {error}
  {shot}
  {log}
</article>
"""


_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Amazon UI test report</title>
  <style>
    :root {{
      --bg: #f4f1ea;
      --ink: #1c1914;
      --muted: #5c564c;
      --card: #fffdf8;
      --line: #e4ddd0;
      --pass: #1f7a4d;
      --pass-bg: #e5f6ec;
      --fail: #b42318;
      --fail-bg: #fde8e6;
      --skip: #8a6914;
      --skip-bg: #f8efd2;
      --accent: #c45c26;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", ui-sans-serif, system-ui, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.45;
    }}
    .hero {{
      background: #1c1914;
      color: #f4f1ea;
      padding: 2.2rem 1.5rem 2rem;
    }}
    .hero h1 {{ margin: 0 0 .35rem; font-size: 1.75rem; letter-spacing: -0.02em; }}
    .hero p {{ margin: 0; color: #d8d0c4; max-width: 42rem; }}
    .wrap {{ max-width: 960px; margin: 0 auto; padding: 0 1.25rem 3rem; }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: .75rem;
      margin: -1.4rem 0 1.5rem;
    }}
    .stat {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 1rem 1.1rem;
      box-shadow: 0 8px 24px rgba(28,25,20,.06);
    }}
    .stat b {{ display: block; font-size: 1.6rem; }}
    .stat span {{ color: var(--muted); font-size: .85rem; }}
    .stat.pass b {{ color: var(--pass); }}
    .stat.fail b {{ color: var(--fail); }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: .5rem;
      margin-bottom: 1rem;
      align-items: center;
    }}
    .toolbar button {{
      border: 1px solid var(--line);
      background: var(--card);
      border-radius: 999px;
      padding: .4rem .9rem;
      cursor: pointer;
      font: inherit;
    }}
    .toolbar button.active {{ background: #1c1914; color: #fffdf8; border-color: #1c1914; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 1.15rem 1.25rem 1.3rem;
      margin-bottom: 1rem;
    }}
    .card header {{ display: flex; flex-wrap: wrap; gap: .5rem .75rem; align-items: baseline; }}
    .card h2 {{ margin: 0; flex: 1 1 12rem; font-size: 1.15rem; }}
    .index {{ color: var(--muted); font-size: .85rem; }}
    .badge {{
      font-size: .75rem;
      font-weight: 700;
      letter-spacing: .04em;
      text-transform: uppercase;
      padding: .2rem .55rem;
      border-radius: 999px;
    }}
    .badge.passed {{ background: var(--pass-bg); color: var(--pass); }}
    .badge.failed {{ background: var(--fail-bg); color: var(--fail); }}
    .badge.skipped {{ background: var(--skip-bg); color: var(--skip); }}
    .why {{ color: var(--muted); margin: .65rem 0 .8rem; }}
    .meta {{ display: flex; flex-wrap: wrap; gap: .4rem; margin-bottom: .8rem; }}
    .chip {{
      font-size: .75rem;
      background: #efe8db;
      border-radius: 999px;
      padding: .15rem .6rem;
    }}
    .chip.quiet {{ background: transparent; border: 1px solid var(--line); color: var(--muted); }}
    h3 {{ font-size: .9rem; margin: .6rem 0 .35rem; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }}
    .steps {{ margin: 0; padding-left: 1.2rem; }}
    .steps li {{ margin: .2rem 0; }}
    .error {{
      margin-top: 1rem;
      background: var(--fail-bg);
      border-radius: 12px;
      padding: .75rem 1rem;
    }}
    .error h4 {{ margin: 0 0 .4rem; color: var(--fail); }}
    pre {{
      white-space: pre-wrap;
      word-break: break-word;
      margin: 0;
      font-size: .85rem;
    }}
    .shot {{ margin: 1rem 0 0; }}
    .shot img {{
      width: 100%;
      max-width: 720px;
      border-radius: 12px;
      border: 2px solid var(--fail);
    }}
    .shot figcaption {{ color: var(--muted); font-size: .85rem; margin-top: .35rem; }}
    details.log {{ margin-top: .8rem; color: var(--muted); }}
    details.log pre {{ margin-top: .4rem; background: #efe8db; padding: .7rem; border-radius: 10px; }}
    .empty {{ color: var(--muted); }}
    footer {{ color: var(--muted); font-size: .85rem; margin-top: 1.5rem; }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap">
      <h1>Amazon UI test report</h1>
      <p>Plain-language results from the pytest-playwright suite. Each card is one customer-facing check on live Amazon.com. Browser: {browser}.</p>
    </div>
  </header>
  <div class="wrap">
    <section class="stats">
      <div class="stat"><b>{total}</b><span>Checks run</span></div>
      <div class="stat pass"><b>{passed}</b><span>Passed</span></div>
      <div class="stat fail"><b>{failed}</b><span>Failed</span></div>
      <div class="stat"><b>{pass_pct}%</b><span>Pass rate</span></div>
      <div class="stat"><b>{duration}</b><span>Browser time · {generated}</span></div>
    </section>
    <div class="toolbar">
      <button type="button" class="active" data-filter="all">All</button>
      <button type="button" data-filter="passed">Passed</button>
      <button type="button" data-filter="failed" {fail_hidden}>Failed</button>
    </div>
    {cards}
    <footer>Generated {generated}. Skipped: {skipped}. Other: {other}. Started {started}.</footer>
  </div>
  <script>
    document.querySelectorAll(".toolbar button").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".toolbar button").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const filter = btn.dataset.filter;
        document.querySelectorAll(".card").forEach((card) => {{
          card.style.display = (filter === "all" || card.dataset.status === filter) ? "" : "none";
        }});
      }});
    }});
  </script>
</body>
</html>
"""
