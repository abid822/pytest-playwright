[![Tests](https://github.com/abid822/pytest-playwright/actions/workflows/run-tests.yml/badge.svg)](https://github.com/abid822/pytest-playwright/actions/workflows/run-tests.yml)

# pytest-playwright

Pytest and Playwright tests for Amazon.com. Each check is a page object that calls locators: specs hold the steps, `pages/` holds the clicks and waits, and `locators/` holds the selectors. Visual checks compare a screenshot to a saved image with pixelmatch. Every run also writes a plain-language HTML report.

Amazon is a live site. When the continue-shopping check shows an "I am human" checkbox and a Continue button, the suite checks the box and clicks Continue. If that page is still up afterward, or an AI-agent interstitial appears, the test is skipped. An access-restricted page, a sign-in puzzle, Amazon's error page, or a page with an empty title is skipped the same way. A regional layout or an experiment can still fail a test when the code has not changed.

## Features

- Specs in `tests/` call page objects. Clicks and waits stay in `pages/`. Selectors stay in `locators/`.
- The sign-in visual check compares a screenshot to a Chromium baseline with pixelmatch.
- Every run writes a plain-language HTML report and a pytest-html debug report.
- `pytest -n auto` runs tests in parallel. Each worker launches its own browser, and the reports are merged at the end.
- `BROWSER` selects Chromium, Firefox, or WebKit. Chromium is the default.
- `pytest --headed` runs the tests with a visible browser window.
- A failed test saves a Playwright trace under `test-results/traces/`. Open the zip at https://trace.playwright.dev. A passing test discards the trace.
- `--device desktop` (the default) keeps the 1280×720 viewport. `--device mobile` emulates an iPhone 14. Tests marked `desktop_only` are skipped on mobile.
- GitHub Actions runs that same suite on all three browsers. A `Jenkinsfile` runs it the same way in Docker.

## Layout

| Path | Contents |
| --- | --- |
| `config/` | `settings.py` — base URL, browser, timeouts, viewport, and the desktop or mobile device profile |
| `locators/` | Selectors: `HomeLocators`, `SearchLocators`, `LanguageLocators`, `LoginLocators`, `NavLocators`, `AutomotiveLocators`, `BestSellersLocators`, `CustomerServiceLocators`, `DealsLocators`, `RegistryLocators`, `NewReleasesLocators`, `GiftCardsLocators`, `SellLocators`, `FindAGiftLocators`, `AmazonHomeLocators`, `BooksLocators`, `BeautyLocators`, `ElectronicsLocators`, `BabyLocators`, `FooterLocators`, `SportsLocators`, `VideoGamesLocators`, `PetSuppliesLocators`, `ProductLocators`, `ToolsLocators`, `AppliancesLocators`, `CameraPhotoLocators`, `SoftwareLocators`, `ComputersLocators`, `ArtsCraftsLocators`, `MusicalInstrumentsLocators`, `HaulLocators`, `OfficeProductsLocators`, `ClothingLocators`, `SmartHomeLocators`, `IndustrialLocators`, `MoviesTvLocators`, `ToysLocators`, `CollectiblesLocators`, `AudibleLocators`, `CellPhonesLocators`, `AppsLocators`, `PrimeVideoLocators`, `RenewedLocators`, `CDsVinylLocators`, `AmazonCustomLocators`, `HandmadeLocators`, `PharmacyLocators`, `GroceryLocators`, `GardenLocators`, `HealthHouseholdLocators`, `AmazonDevicesLocators`, `AmazonKidsLocators`, `TelevisionsLocators`, `OutletLocators`, `SubscribeSaveLocators`, `PrimeLocators`, `LocationLocators`, `ResaleLocators`, `TradeInLocators`, `AlexaSkillsLocators`, `CartLocators`, `LogoLocators` |
| `pages/` | Page objects: `BasePage`, `HomePage`, `LoginPage`, `SearchResultsPage`, `AutomotivePage`, `BestSellersPage`, `CustomerServicePage`, `DealsPage`, `RegistryPage`, `NewReleasesPage`, `GiftCardsPage`, `SellPage`, `FindAGiftPage`, `AmazonHomePage`, `BooksPage`, `BeautyPage`, `ElectronicsPage`, `BabyPage`, `FooterPage`, `SportsPage`, `VideoGamesPage`, `PetSuppliesPage`, `ProductPage`, `ToolsPage`, `AppliancesPage`, `CameraPhotoPage`, `SoftwarePage`, `ComputersPage`, `ArtsCraftsPage`, `MusicalInstrumentsPage`, `HaulPage`, `OfficeProductsPage`, `ClothingPage`, `SmartHomePage`, `IndustrialPage`, `MoviesTvPage`, `ToysPage`, `CollectiblesPage`, `AudiblePage`, `CellPhonesPage`, `AppsPage`, `PrimeVideoPage`, `RenewedPage`, `CDsVinylPage`, `AmazonCustomPage`, `HandmadePage`, `PharmacyPage`, `GroceryPage`, `GardenPage`, `HealthHouseholdPage`, `AmazonDevicesPage`, `AmazonKidsPage`, `TelevisionsPage`, `OutletPage`, `SubscribeSavePage`, `PrimePage`, `LocationPage`, `ResalePage`, `TradeInPage`, `AlexaSkillsPage`, `CartPage`, `LogoPage` |
| `tests/` | Pytest modules. Specs call page objects and leave selectors in `locators/` |
| `utils/` | `friendly_report.py` (HTML summary) and `visual.py` (pixelmatch) |
| `data/` | `hamburger_menu.json` — All menu labels. The test asserts a stable core set and warns on the rest |
| `baselines/` | `amazon_login_form.png` for the sign-in visual check |
| `assets/` | `style.css`, a pytest-html stylesheet kept in the repo. The debug report is self-contained and carries its own CSS |
| `conftest.py` | Browser launch, device context, failure traces, page fixtures, and the report hooks |
| `pytest.ini` | Test path, markers (including `desktop_only`), and the pytest-html report |
| `requirements.txt` | pytest, Playwright, pytest-html, pytest-rerunfailures, pytest-xdist, Pillow, pixelmatch |
| `.env.example` | Sample values for the variables below |

`utils/visual.py` uses `baselines/amazon_login_form.<platform>.png` when that file exists (for example `amazon_login_form.darwin.png`). Otherwise it uses `baselines/amazon_login_form.png`.

## Tests

| File | What it covers |
| --- | --- |
| `tests/test_login.py` | Opens sign-in from the header, submits `invalidemailgmail.com`, and expects the invalid-email error plus the helper links. Also rejects each of the 20 fake pairs in `data/login_credentials.json`. Markers: `login`, `smoke` (the single bad-email check only). |
| `tests/test_login_visual.py` | Opens sign-in and compares the login form to `baselines/amazon_login_form.png`. The email box is masked because its focus ring changes between runs. Markers: `login_visual`, `chromium_only`, `desktop_only`. Skipped on Firefox and WebKit because the baseline is a Chromium screenshot, and skipped with `--device mobile` because the baseline is the desktop form. |
| `tests/test_nav_tabs.py` | Opens home and checks that Best Sellers, the deals tab, Prime, and Sell are in the top nav. The deals tab may read Today's Deals or a seasonal event. Markers: `smoke`, `tabs`, `desktop_only`. |
| `tests/test_nav_container.py` | Opens home, checks the top nav strip is visible, and checks that more than five tab links are present. Markers: `tabs`, `desktop_only`. |
| `tests/test_nav_hamburger.py` | Opens the All menu, requires a stable core set of labels (other JSON labels and extra live items are only printed), drags the scrollbar, and checks that Sign in is visible. Markers: `tabs`, `smoke`, `desktop_only`. |
| `tests/test_cart.py` | Searches for `usb c charging cable`, adds the first result, and checks the header cart count is no longer 0. Markers: `cart`, `smoke`. |
| `tests/test_empty_cart.py` | Opens the header cart on a fresh session and checks the cart page is empty. Marker: `cart`. |
| `tests/test_logo.py` | Opens a page that is not home, clicks the header logo, and checks the home search box is back. Marker: `logo`. |
| `tests/test_search_pagination.py` | Searches for `hardcover notebook`, records organic titles on page 1, opens page 2, and checks the titles changed. Markers: `search`, `desktop_only`. Mobile web has no numbered page strip. |
| `tests/test_search_no_results.py` | Searches for a query that matches nothing and checks the empty-state message, with no product cards. Marker: `search`. |
| `tests/test_search_four_stars.py` | Searches for `stainless steel water bottle`, applies 4 Stars & Up, and checks the filter stays selected with ratings of 4 or higher. Markers: `search`, `desktop_only`. The left-nav refinement is desktop-only. |
| `tests/test_search_suggestions.py` | Types `wireless` in the search box, checks the suggestion dropdown, and opens a suggestion that includes that prefix. Markers: `search`, `desktop_only`. The desktop suggestion dropdown is desktop-only. |
| `tests/test_search_department.py` | Opens the header department list, checks Books, Electronics, Computers, and Toys & Games, then searches Books for `python` and checks the results stay in Books. Markers: `search`, `desktop_only`. The header department list is desktop-only. |
| `tests/test_automotive.py` | Opens Automotive, adds a 2023 Tesla Model 3 to Your Garage, logs whether "More vehicle information needed" is showing, searches seat covers, sorts Price: Low to High, adds the first result, opens the cart, and saves screenshots of both. Markers: `automotive`, `smoke`, `ci_skip`. |
| `tests/test_language.py` | Opens language settings from the header EN control. English stays selected, Spanish is offered, and the form is left unsaved. Marker: `language`. |
| `tests/test_location.py` | Opens Deliver to from the header, checks the empty ZIP code field and Canada, the United Kingdom, Japan, and Mexico, and leaves the location unchanged. Markers: `location`, `desktop_only`. The header chooser is desktop-only. |
| `tests/test_bestsellers.py` | Opens Best Sellers, checks Books, Electronics, Home & Kitchen, and Toys & Games, then opens Electronics and checks the #1 product. Markers: `bestsellers`, `desktop_only`. The department column is desktop-only. |
| `tests/test_customer_service.py` | Opens Customer Service, checks the help search and the core topics, then opens Shipping and Delivery and checks that articles such as Shipping Rates and Times are listed. Marker: `help`. |
| `tests/test_deals.py` | Opens Today's Deals (or the seasonal event page it redirects to), checks Lightning deals, Electronics, Home, and Books, then opens Electronics and checks that deal cards still show a price or a discount. Marker: `deals`. |
| `tests/test_registry.py` | Opens Registry, checks Baby Registry, Wedding Registry, and Gift List, then opens Baby Registry and checks that find-by-name is ready. Marker: `registry`. |
| `tests/test_new_releases.py` | Opens New Releases, checks Books, Electronics, Home & Kitchen, and Computers & Accessories, then opens Electronics and checks the #1 product. Markers: `new_releases`, `desktop_only`. The department column is desktop-only. |
| `tests/test_movers_and_shakers.py` | Opens Movers & Shakers, checks the department column, then opens Electronics and checks for a product link or the empty-category notice. Markers: `movers_and_shakers`, `desktop_only`. The department column is desktop-only. |
| `tests/test_most_wished_for.py` | Opens Most Wished For, checks the department column, then opens Books and checks for a product link or the empty-category notice. Markers: `most_wished_for`, `desktop_only`. The department column is desktop-only. |
| `tests/test_most_gifted.py` | Opens Most Gifted, checks the department column, then opens Books and checks for a product link or the empty-category notice. Markers: `most_gifted`, `desktop_only`. The department column is desktop-only. |
| `tests/test_gift_cards.py` | Opens Gift Cards, checks occasion, brand, category, and delivery type, then opens a Birthday eGift card and checks that it shows a price. Marker: `gift_cards`. |
| `tests/test_sell.py` | Opens Sell on Amazon, checks the account steps, then opens selling plans and checks that Individual and Professional each show a price. Marker: `sell`. |
| `tests/test_find_a_gift.py` | Opens Find a Gift, checks occasion, interest, and recipient, then opens Birthdays and checks that a gift shows a price. Marker: `find_a_gift`. |
| `tests/test_amazon_home.py` | Opens Amazon Home, checks Shop by Room, Furniture, Kitchen & Dining, and Bed & Bath, then opens Kitchen & Dining and checks that a product shows a price. Markers: `amazon_home`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_books.py` | Opens Books, checks the store sections and top categories, then opens Literature & Fiction and checks that a book shows a price. Marker: `books`. |
| `tests/test_beauty.py` | Opens Beauty, checks Makeup, Skin Care, Hair Care, and Fragrance, then opens Makeup and checks that a product shows a price. Markers: `beauty`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_electronics.py` | Opens Electronics, checks Cell Phones, Computers, TV & Video, and Headphones, then opens Headphones and checks that a product shows a price. Markers: `electronics`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_baby.py` | Opens the Baby store, checks Strollers, Car Seats, Nursery, and Feeding, then opens Strollers and checks that a product shows a price. Markers: `baby`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_footer.py` | Opens the home footer. When the four columns are there, checks Get to Know Us, Make Money with Us, Amazon Payment Products, and Let Us Help You, then uses Back to top. When Amazon serves the shorter legal card, checks Customer Service, About Amazon, Conditions of Use, and Privacy Notice. Markers: `footer`, `desktop_only`. |
| `tests/test_sports.py` | Opens Sports & Outdoors, checks Outdoor Recreation, Cycling, Exercise & Fitness, and Golf, then opens Cycling and checks that a product shows a price. Markers: `sports`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_video_games.py` | Opens Video Games, checks PS5, Xbox Series X\|S, Switch, and PC, then opens Digital Games and checks that a product shows a price. Markers: `video_games`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_pet_supplies.py` | Opens Pet Supplies, checks Dogs, Cats, Fish & Aquatics, and Small Animals, then opens Dogs and checks that a product shows a price. Markers: `pet_supplies`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_product.py` | Searches for `aaa batteries`, opens the first organic result, and checks that the product page shows a title, a price, and Add to cart. Markers: `product`, `desktop_only`. The desktop buy box is desktop-only. |
| `tests/test_product_add_to_cart.py` | Searches for `aaa batteries`, opens the first organic result, adds it from the product detail page, and checks the Added to Cart confirmation and header cart count. Markers: `product`, `cart`, `desktop_only`. The desktop buy box is desktop-only. |
| `tests/test_tools.py` | Opens Tools & Home Improvement, checks Power & Hand Tools, Lighting & Ceiling Fans, Kitchen & Bath Fixtures, and Smart Home, then opens Power & Hand Tools and checks that a product shows a price. Markers: `tools`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_appliances.py` | Opens Appliances, checks Refrigeration, Cooking, Washers & Dryers, and Dishwashers, then opens Dishwashers and checks that a product shows a price. Markers: `appliances`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_camera_photo.py` | Opens Camera & Photo, checks DSLR Cameras, Mirrorless Cameras, Lenses, and Camcorders, then opens Camcorders and checks that a product shows a price. Markers: `camera_photo`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_software.py` | Opens Software, checks PC, Mac, Software for Students, and Small Business Software, then opens Software for Students and checks that a product shows a price. Markers: `software`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_computers.py` | Opens Computers, checks Laptops, Desktops, Monitors, and Tablets, then opens Laptops and checks that a product shows a price. Markers: `computers`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_arts_crafts.py` | Opens Arts, Crafts & Sewing, checks Fabric, Art Supplies, Scrapbooking, and Knitting & Crochet, then opens Fabric and checks that a product shows a price. Markers: `arts_crafts`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_musical_instruments.py` | Opens Musical Instruments, checks Guitars, Bass, Keyboards, and Amplifiers & Effects, then opens Amplifiers & Effects and checks that a product shows a price. Markers: `musical_instruments`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_haul.py` | Opens Amazon Haul, checks Women, Men, Kids, and Home, then opens Women and checks that a product shows a price. Markers: `haul`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_office_products.py` | Opens Office Products, checks Office Deals, School Supplies, Printers, Ink & Toner, and Projectors, then opens School Supplies and checks that a product shows a price. Markers: `office_products`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_clothing.py` | Opens Clothing, Shoes & Jewelry, checks Women, Men, Kids, and Luggage, then opens Luggage and checks that a product shows a price. Markers: `clothing`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_smart_home.py` | Opens Smart Home, checks Lighting, Plugs, Cameras, and Home Entertainment, then opens Cameras and checks that a product shows a price. Markers: `smart_home`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_industrial.py` | Opens Industrial & Scientific, checks Janitorial & Facilities, Safety Supplies, Medical Supplies, and Food Service, then opens Food Service and checks that a product shows a price. Markers: `industrial`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_movies_tv.py` | Opens Movies & TV, checks Movies, TV shows, Blu-ray, and 4K Store, then opens Blu-ray and checks that a product shows a price. Markers: `movies_tv`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_toys.py` | Opens Toys & Games, checks Toys & Games, Shop Toys by Character, Shop Best Selling Toys, and Shop Newly Released Toys, then opens Shop Toys by Character and checks that a product shows a price. Markers: `toys`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_collectibles.py` | Opens Collectibles & Fine Art, checks Collectibles & Fine Art, Sports Collectibles, Entertainment Collectibles, and Collectible Coins, then opens Collectible Coins and checks that a product shows a price. Markers: `collectibles`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_audible.py` | Opens Audible, checks Audible Membership, Audiobook Deals, Now Trending, and Categories, then opens Audiobook Deals and checks that an audiobook shows a price. Markers: `audible`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_cell_phones.py` | Opens Cell Phones & Accessories, checks Cell Phones, Accessories, Cases, and Wearable Technology, then opens Cell Phones and checks that a product shows a price. Markers: `cell_phones`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_apps.py` | Opens Apps & Games, checks Fire Tablet Apps, Fire TV Apps, and Games, then opens Fire Tablet Apps and checks that a product shows a price. Markers: `apps`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_prime_video.py` | Opens Prime Video, checks that a carousel is listed, and checks that a title card shows a name. Markers: `prime_video`, `desktop_only`. |
| `tests/test_renewed.py` | Opens Amazon Renewed, checks Explore popular brands and The Renewed promise, then checks that a refurbished product shows a price. Markers: `renewed`, `desktop_only`. |
| `tests/test_cds_vinyl.py` | Opens CDs & Vinyl, checks Pop, Rock, Jazz, and Classical Music, then opens Rock and checks that an album shows a price. Markers: `cds_vinyl`, `desktop_only`. The genre column is desktop-only. |
| `tests/test_amazon_custom.py` | Opens Amazon Custom, checks Kitchen, Jewelry, Pets, and Home, then opens Jewelry and checks that a product shows a price. Markers: `amazon_custom`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_handmade.py` | Opens Handmade, checks Home decor, Jewelry, Beauty & personal care, and Kitchen & dining, then opens Jewelry and checks that a product shows a price. Markers: `handmade`, `desktop_only`. The shop tiles are desktop-only. |
| `tests/test_pharmacy.py` | Opens Amazon Pharmacy, checks How it works, PillPack, RxPass, and the medication search, then opens RxPass and checks that it shows a monthly price. Marker: `pharmacy`. |
| `tests/test_grocery.py` | Opens Grocery, checks Snacks, Beverages, Breakfast, and Candy & Chocolate, then checks that a product shows a price. Markers: `grocery`, `desktop_only`. The aisle cards are desktop-only. |
| `tests/test_amazon_devices.py` | Opens Amazon Devices, checks Echo, Amazon Alexa Tablets, Home security, and Kindle, then opens Kindle and checks that an e-reader shows a price. Markers: `amazon_devices`, `desktop_only`. The store sections are desktop-only. |
| `tests/test_garden.py` | Opens Patio, Lawn & Garden, checks Garden tools, Grills, Patio heaters, and Outdoor storage, then opens Outdoor storage and checks that a product shows a price. Markers: `garden`, `desktop_only`. The category tiles are desktop-only. |
| `tests/test_health_household.py` | Opens Health & Household, checks Cleaning Supplies, Paper & Plastic, Laundry, and Dishwashing, then opens Laundry and checks that a product shows a price. Markers: `health_household`, `desktop_only`. The aisle cards are desktop-only. |
| `tests/test_televisions.py` | Opens Televisions, checks Televisions, Blu-ray Players, Streaming Media Players, and Home Theater Systems, then opens Streaming Media Players and checks that a product shows a price. Markers: `televisions`, `desktop_only`. The store category strip is desktop-only. |
| `tests/test_outlet.py` | Opens Amazon Outlet, checks Fashion, Home, Kitchen, and Electronics, then opens Kitchen and checks that a product shows a price. Markers: `outlet`, `desktop_only`. The department tiles are desktop-only. |
| `tests/test_subscribe_save.py` | Opens Subscribe & Save, checks Household, Baby Care, Pet Supplies, and Grocery, then opens Grocery and checks that a product shows a price. Markers: `subscribe_save`, `desktop_only`. The category tiles are desktop-only. |
| `tests/test_prime.py` | Opens Amazon Prime, checks Fast, free delivery, Unlimited streaming, and Amazon Music with Prime, then checks that Prime Monthly shows a price. Markers: `prime`, `desktop_only`. The plan chooser is desktop-only. |
| `tests/test_resale.py` | Opens Amazon Resale, checks open-box electronics, home and kitchen, and last-chance deals, then checks that a product shows a price. Markers: `resale`, `desktop_only`. The showcase rows are desktop-only. |
| `tests/test_trade_in.py` | Opens Amazon Trade-In, checks the program steps, then checks that a device shows a price. Markers: `trade_in`, `desktop_only`. The shop row is desktop-only. |
| `tests/test_amazon_kids.py` | Opens Amazon Kids, checks Built for kids, Age-appropriate, and Kids+ included, then checks Ages 3–5, Ages 6–9, and Ages 10–12 and that a device shows a price. Markers: `amazon_kids`, `desktop_only`. The age groups are desktop-only. |
| `tests/test_alexa_skills.py` | Opens Alexa Skills, checks How to use Alexa Skills, Top Alexa Skills, Top Games Skills, and Top Audio Skills, then checks that a skill shows a price. Markers: `alexa_skills`, `desktop_only`. The skill rows are desktop-only. |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
playwright install firefox
playwright install webkit
cp .env.example .env
set -a && source .env && set +a
```

On Windows, activate with `.venv\Scripts\activate`.

`config/settings.py` reads the process environment. Export `.env` as above, or pass the variables on the command line (`HEADLESS=true pytest`). `.env` is gitignored. `.env.example` is the sample that stays in the repo.

| Variable | Default | Role |
| --- | --- | --- |
| `BASE_URL` | `https://www.amazon.com/` | Site the tests open |
| `BROWSER` | `chromium` | `chromium`, `firefox`, or `webkit` |
| `BROWSER_CHANNEL` | `chrome` | Chromium only. `chrome` uses installed Google Chrome. An empty value uses Playwright's Chromium. Ignored for Firefox and WebKit |
| `HEADLESS` | `false` | `1`, `true`, `yes`, or `on` hide the window. Any other value shows it |
| `SLOW_MO` | `250` when headed, `0` when headless | Milliseconds to pause between Playwright actions |
| `DEFAULT_TIMEOUT_MS` | `15000` | Timeout for actions and `expect` assertions |
| `VIEWPORT_WIDTH` | `1280` | Browser width in pixels |
| `VIEWPORT_HEIGHT` | `720` | Browser height in pixels |

## Run

From the repository root, with the virtualenv active and the variables exported:

```bash
pytest
pytest tests/test_cart.py
pytest tests/test_cart.py::test_add_cheap_cable_to_cart
pytest -m smoke
pytest -n auto
pytest --device mobile
HEADLESS=true BROWSER=firefox pytest -n auto
HEADLESS=true BROWSER=webkit pytest
```

Headed is the default (`HEADLESS=false`): a visible window, with `SLOW_MO` at 250 ms unless you set it. With `BROWSER=chromium` and `BROWSER_CHANNEL=chrome`, that window is Google Chrome. Headless:

```bash
HEADLESS=true pytest
```

`-n auto` (pytest-xdist) starts one worker per CPU. Each worker opens its own browser. `reports/report.html` and `reports/pytest-debug.html` are written once, after the workers finish. Screenshot files include the worker id so they do not overwrite each other, for example `reports/amazon_login_form_actual.gw0.png` and `reports/seat_covers_cart.gw0.png`. A normal run without `-n` keeps the unsuffixed names.

`pytest.ini` also defines `login`, `cart`, `tabs`, `automotive`, `search`, `language`, `location`, `bestsellers`, `help`, `deals`, `registry`, `new_releases`, `movers_and_shakers`, `most_wished_for`, `most_gifted`, `gift_cards`, `sell`, `find_a_gift`, `amazon_home`, `books`, `beauty`, `electronics`, `baby`, `footer`, `sports`, `video_games`, `pet_supplies`, `product`, `tools`, `appliances`, `camera_photo`, `software`, `computers`, `arts_crafts`, `musical_instruments`, `haul`, `office_products`, `clothing`, `smart_home`, `industrial`, `movies_tv`, `toys`, `collectibles`, `audible`, `cell_phones`, `apps`, `prime_video`, `renewed`, `cds_vinyl`, `amazon_custom`, `handmade`, `pharmacy`, `grocery`, `garden`, `health_household`, `amazon_devices`, `amazon_kids`, `televisions`, `outlet`, `subscribe_save`, `prime`, `resale`, `trade_in`, `alexa_skills`, `ci_skip`, `chromium_only`, and `desktop_only`. `--strict-markers` is on, so an unknown marker fails collection.

## Devices

`--device` picks the browser profile for the run. The default is `desktop`, which keeps the current viewport (`VIEWPORT_WIDTH` by `VIEWPORT_HEIGHT`, 1280×720 unless you change those variables).

```bash
pytest --device desktop
pytest --device mobile
HEADLESS=true pytest --device mobile -n auto
```

`--device mobile` uses Playwright's built-in iPhone 14 descriptor: viewport, user agent, and touch. Chromium and WebKit also set `is_mobile`. Firefox omits `is_mobile`, which that browser does not accept.

`desktop_only` marks a test that checks the desktop site: the top nav, the All menu, the numbered search-page strip, the desktop footer, or the desktop sign-in screenshot. With `--device mobile`, those tests are skipped. Cart, sign-in, and language settings still run. The mobile header uses its own search box and Sign in link, and language settings open from the footer. The marker is registered in `pytest.ini`.

## Continuous Integration

[`.github/workflows/run-tests.yml`](.github/workflows/run-tests.yml) runs on every push to `main`, on pull requests, every day at 13:00 UTC (`0 13 * * *`), and when the workflow is started by hand. The workflow uses `ubuntu-latest` and Python 3.12, caches pip, and installs `requirements.txt`.

The test job is a matrix over `chromium`, `firefox`, and `webkit` with `fail-fast: false`, so one browser does not cancel the others. Each job installs only that browser, with its system libraries (`playwright install --with-deps`). It sets `HEADLESS=true`, `SLOW_MO=0`, `BROWSER` to the matrix value, and an empty `BROWSER_CHANNEL` so Chromium is the Playwright build rather than installed Google Chrome. The other variables in `.env.example` (`BASE_URL`, `DEFAULT_TIMEOUT_MS`, `VIEWPORT_WIDTH`, `VIEWPORT_HEIGHT`) are set to those sample values. Pull requests run `pytest -n auto --reruns 1 tests/test_sell.py tests/test_login.py::test_invalid_login`. Pushes to `main`, the daily schedule, and manual runs keep `pytest -n auto -m "not ci_skip" --reruns 1`. The extra retry covers a dropped connection. It does not change what a test asserts.

`ci_skip` is for a test that cannot pass on a GitHub-hosted runner. Right now that is only `tests/test_automotive.py::test_add_2023_tesla_model_3_to_garage`: the Your Garage year/make/model control does not open in headless Chromium. It is deselected on every browser. CI keeps the default `--device desktop`.

`chromium_only` is for the sign-in pixel check. The baseline image is Chromium. Firefox and WebKit skip that test instead of comparing against a screenshot they cannot match.

Each job uploads `reports/` as `reports-chromium`, `reports-firefox`, or `reports-webkit`, including when tests fail. Open the workflow run on GitHub and download the artifact for that browser. It contains `report.html` and `pytest-debug.html`.

When a job fails, it also uploads `test-results/traces` as `traces-chromium`, `traces-firefox`, or `traces-webkit`.

## Jenkins

GitHub Actions stays the main CI. To run the same suite in Jenkins on a Mac, from the repository root:

```bash
docker compose up -d
```

Open http://localhost:8080 and log in. The user is `admin` and the password is `admin` (change me, or set `JENKINS_ADMIN_ID` and `JENKINS_ADMIN_PASSWORD`). Open the `pytest-playwright` job and click Build.

The image installs Pipeline, Docker Pipeline, Git, JUnit, Timestamper, Configuration as Code, and Job DSL. The job uses the `Jenkinsfile` on `main`.

## Reports

`reports/` is gitignored. A run writes:

- `reports/report.html` — plain-language cards (title, steps, outcome, and the error). A failed test includes a page screenshot when the browser can still capture one.
- `reports/pytest-debug.html` — pytest-html output configured in `pytest.ini`.

The automotive test also saves `reports/seat_covers_added_to_cart.png` and `reports/seat_covers_cart.png`.

On a visual mismatch, `utils/visual.py` writes `reports/amazon_login_form_actual.png` and `reports/amazon_login_form_diff.png`. If the baseline file is missing, that run saves the current screenshot as the baseline. Under `pytest -n`, those files include the worker id.

## Traces

A failure writes `test-results/traces/<test-name>.<worker-id>.zip`. The trace includes screenshots, DOM snapshots, and the test sources. A pass discards the trace, so no zip is left behind. `test-results/` is gitignored.

With `pytest -n`, the worker id is the xdist name (`gw0`, `gw1`, ...), for example `test_invalid_login.gw0.zip`. A run without `-n` uses `local`, for example `test_invalid_login.local.zip`.

Open the zip at https://trace.playwright.dev. Drag the file onto the page. The viewer shows each action, the page snapshot, and the source line.

Author: Abidur Chowdhury, [abidur.net](https://abidur.net)


Tip: run a single test with `pytest -k <name>` to keep feedback quick.

Tip: use `pytest --collect-only -q` to list the available tests.

Tip: use `pytest -x` to stop at the first failure.

Tip: use `pytest -v` for one line per test result.

Tip: use `pytest --lf` to re-run only the tests that failed last time.

Tip: use `pytest -q` for quieter output.

Tip: use `pytest -s` to show print output while tests run.

Tip: use `pytest --maxfail=2` to stop after two failures.

Tip: use `pytest --durations=3` to see the three slowest tests.

Tip: use `pytest --co -q` to list tests without running them.

Tip: use `pytest -rs` to see why tests were skipped.

Tip: use `pytest --tb=short` for shorter tracebacks.

Tip: use `pytest --tb=line` to show one line per failure.

Tip: use `pytest --showlocals` to print local variables in tracebacks.

Tip: use `pytest --setup-show` to see fixture setup and teardown order.

Tip: use `pytest --lf --ff` to run last failures first, then the rest.

Tip: use `pytest --version` to check which pytest version is installed.

Tip: use `pytest --help` to list all available command-line options.

Tip: use `pytest --co` to collect tests without running them.

Tip: use `pytest --strict-markers` to catch misspelled marker names.

Tip: use `pytest -x` to stop at the first failure.

Tip: use `pytest -q` for quieter output.

Tip: use `pytest -v` for verbose test names.

Tip: use `pytest -k name` to run tests matching a name.

Tip: use `pytest --collect-only` to list tests without running them.


All tests are run with pytest.


The `baselines/` folder holds the saved screenshot used by the sign-in visual check.


The `.env.example` file holds sample values for the environment variables.
The `pytest.ini` file sets the test path, the markers, and the pytest-html report.

The `data/` folder holds `hamburger_menu.json`, which lists the All menu labels.

Tip: use `pytest --maxfail=2` to stop after two failures.

Tip: use `pytest --lf` to rerun only the tests that failed last time.

Tip: use `pytest -s` to show print output while tests run.


Tip: use `pytest --tb=short` for shorter failure tracebacks.


Tip: use `pytest --co -q` to list test names without running them.


Tip: use `pytest --durations=3` to show the three slowest tests.


Tip: use `pytest --tb=no` to hide tracebacks.

Tip: use `pytest --tb=line` for one-line failure tracebacks.



Tip: use `pytest -ra` to show a summary of skipped, failed, and error tests.

Tip: use `pytest --cache-show` to show cached values from the last run.

Tip: use `pytest --durations=0` to show how long every test took.

Tip: use `pytest --markers` to list the registered markers.


Tip: use `pytest --fixtures` to list the available fixtures.

Tip: use `pytest --disable-warnings` to hide warning summaries.


Tip: use `pytest --trace-config` to show where the active configuration came from.


Tip: use `pytest --tb=long` to show full tracebacks.

Tip: use `pytest -rA` to show a summary for all tests, including passes.

Tip: use `pytest --setup-show` to show fixtures used by each test.


Tip: use `pytest -x` to stop at the first failing test.


Tip: use `pytest --cache-clear` to clear the cache before the run.

Tip: use `pytest --color=no` to turn off colored output.



Tip: use `pytest -rf` to show a summary of failed tests.

Tip: use `pytest --color=yes` to force colored output.

Tip: use `pytest --color=auto` to color output only when writing to a terminal.


Tip: use `pytest -vv` to show full test names and more detailed diffs.


Tip: use `pytest --sw` to stop on the first failure and continue from that test on the next run.

Tip: use `pytest --full-trace` to show the full Python traceback on errors.

Tip: use `pytest --pdb` to drop into the debugger when a test fails.

Tip: use `pytest --no-header` to hide the pytest header.


Tip: use `pytest --noconftest` to skip loading conftest.py files.


Tip: use `pytest -rx` to show a summary of xfailed and xpassed tests.

Tip: use `pytest -rw` to show warnings in the terminal summary.



Tip: use `pytest -rp` to show a summary of passed tests.


Tip: use `pytest --durations=5` to show the five slowest tests.


Tip: use `pytest --junitxml=report.xml` to write a JUnit XML report.

Tip: use `pytest --log-cli-level=INFO` to show log messages while tests run.

Tip: use `pytest --log-cli-level=DEBUG` to show debug log messages while tests run.


Tip: use `pytest --basetemp=tmp` to put temporary test files in a tmp directory.
Tip: use `pytest --collect-only` to list collected tests without running them.
Tip: use `pytest --strict-config` to treat unknown configuration options as errors.

Tip: use `pytest --fixtures-per-test` to show the fixtures used by each test.

Tip: use `pytest --log-file=pytest.log` to write log messages to a file.


Tip: use `pytest --rootdir=.` to set the root directory for test collection.

Tip: use `pytest --continue-on-collection-errors` to keep collecting tests after a collection error.
Tip: use `pytest --setup-only` to run fixtures without running the test body.

Tip: use `pytest --tb=auto` to use the default traceback style.

Tip: use `pytest --tb=native` to show the standard Python traceback.

Tip: use `pytest --no-summary` to hide the test summary.


Tip: use `pytest --trace` to drop into the debugger at the start of each test.


Tip: use `pytest --doctest-modules` to run doctests found in Python modules.

Tip: use `pytest --ignore=tests/test_sanity.py` to skip collecting that file.

Tip: use `pytest --import-mode=importlib` to import test modules with importlib.


Tip: use `pytest --nf` to run tests from new files first.

Tip: use `pytest --ff` to run tests that failed last time before the rest.



Tip: use `pytest --confcutdir=tests` to limit conftest.py loading to the tests directory.


Tip: use `pytest --import-mode=prepend` to put the test directory first on sys.path.

Tip: use `pytest --runxfail` to run tests marked xfail as ordinary tests.

Tip: use `pytest --override-ini=addopts=` to override the addopts setting for one run.


Tip: use `pytest --log-cli-level=WARNING` to show warning-level log messages while tests run.


Tip: use `pytest --log-level=INFO` to set the logging level for captured logs.

Tip: use `pytest --log-level=DEBUG` to set the captured logging level to debug.

Tip: use `pytest --log-level=CRITICAL` to set the captured logging level to critical.

Tip: use `pytest --log-level=WARNING` to set the captured logging level to warning.

Tip: use `pytest --log-level=ERROR` to set the captured logging level to error.

Tip: use `pytest --log-cli-level=ERROR` to show error-level log messages while tests run.

Tip: use `pytest --verbose` to show each test name and its result.

Tip: use `pytest --log-format="%(levelname)s %(message)s"` to set the format of live log messages.

Tip: use `pytest --log-date-format="%H:%M:%S"` to set the timestamp format of log messages.

Tip: use `pytest --log-file-level=INFO` to set the logging level written to the log file.

Tip: use `pytest --log-file-level=DEBUG` to set the logging level written to the log file to debug.

Tip: use `pytest --log-file-level=WARNING` to set the logging level written to the log file to warning.

Tip: use `pytest --log-file-level=ERROR` to set the logging level written to the log file to error.

Tip: use `pytest --log-file-level=CRITICAL` to set the logging level written to the log file to critical.

Tip: use `pytest --log-cli-format="%(levelname)s %(message)s"` to set the format of live log messages.

Tip: use `pytest --log-cli-date-format="%H:%M:%S"` to set the timestamp format of live log messages.
Tip: use `pytest --code-highlight=no` to turn off syntax highlighting in tracebacks.

Tip: use `pytest --setup-plan` to show which fixtures would run without executing the tests.

Tip: use `pytest --log-cli-level=CRITICAL` to show only critical log messages while tests run.

Tip: use `pytest --log-file-mode=w` to overwrite the log file on each run.
Tip: use `pytest --log-file-mode=a` to append log messages to the log file.

Tip: use `pytest --show-capture=no` to hide captured output in failure reports.
Tip: use `pytest --show-capture=stdout` to show captured stdout in failure reports.
Tip: use `pytest --show-capture=stderr` to show captured stderr in failure reports.

Tip: use `pytest --show-capture=all` to show all captured output in failure reports.

Tip: use `pytest --exitfirst` to stop the run after the first failure.

Tip: use `pytest --stepwise` to stop at the first failure and continue from that test on the next run.

Tip: use `pytest --stepwise-skip` to skip the first failing test and continue stepwise from the next one.

Tip: use `pytest --failed-first` to run tests that failed last time before the rest.
