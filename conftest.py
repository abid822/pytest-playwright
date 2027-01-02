import base64
import os
import re
from dataclasses import asdict

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect, sync_playwright

from config.settings import (
    ROOT,
    browser_context_options,
    normalize_device,
    settings,
)
from pages.amazon_basics_page import AmazonBasicsPage
from pages.amazon_custom_page import AmazonCustomPage
from pages.amazon_devices_page import AmazonDevicesPage
from pages.amazon_kids_page import AmazonKidsPage
from pages.amazon_home_page import AmazonHomePage
from pages.amazon_music_page import AmazonMusicPage
from pages.amazon_photos_page import AmazonPhotosPage
from pages.amazon_second_chance_page import AmazonSecondChancePage
from pages.alexa_skills_page import AlexaSkillsPage
from pages.appliances_page import AppliancesPage
from pages.arts_crafts_page import ArtsCraftsPage
from pages.audible_page import AudiblePage
from pages.automotive_page import AutomotivePage
from pages.baby_page import BabyPage
from pages.beauty_page import BeautyPage
from pages.bestsellers_page import BestSellersPage
from pages.books_page import BooksPage
from pages.kindle_store_page import KindleStorePage
from pages.kindle_unlimited_page import KindleUnlimitedPage
from pages.legal_page import LegalPage
from pages.coupons_page import CouponsPage
from pages.camera_photo_page import CameraPhotoPage
from pages.cart_page import CartPage
from pages.cds_vinyl_page import CDsVinylPage
from pages.apps_page import AppsPage
from pages.cell_phones_page import CellPhonesPage
from pages.clothing_page import ClothingPage
from pages.collectibles_page import CollectiblesPage
from pages.computers_page import ComputersPage
from pages.haul_page import HaulPage
from pages.handmade_page import HandmadePage
from pages.industrial_page import IndustrialPage
from pages.prime_video_page import PrimeVideoPage
from pages.renewed_page import RenewedPage
from pages.resale_page import ResalePage
from pages.trade_in_page import TradeInPage
from pages.customer_service_page import CustomerServicePage
from pages.deals_page import DealsPage
from pages.electronics_page import ElectronicsPage
from pages.find_a_gift_page import FindAGiftPage
from pages.footer_page import FooterPage
from pages.garden_page import GardenPage
from pages.health_household_page import HealthHouseholdPage
from pages.gift_cards_page import GiftCardsPage
from pages.grocery_page import GroceryPage
from pages.home_page import HomePage
from pages.movers_and_shakers_page import MoversAndShakersPage
from pages.most_gifted_page import MostGiftedPage
from pages.most_wished_for_page import MostWishedForPage
from pages.new_releases_page import NewReleasesPage
from pages.registry_page import RegistryPage
from pages.location_page import LocationPage
from pages.logo_page import LogoPage
from pages.login_page import LoginPage
from pages.search_results_page import SearchResultsPage
from pages.sell_page import SellPage
from pages.smart_home_page import SmartHomePage
from pages.software_page import SoftwarePage
from pages.sports_page import SportsPage
from pages.subscribe_save_page import SubscribeSavePage
from pages.tools_page import ToolsPage
from pages.televisions_page import TelevisionsPage
from pages.toys_page import ToysPage
from pages.video_games_page import VideoGamesPage
from pages.pet_supplies_page import PetSuppliesPage
from pages.pharmacy_page import PharmacyPage
from pages.prime_page import PrimePage
from pages.product_page import ProductPage
from pages.musical_instruments_page import MusicalInstrumentsPage
from pages.office_products_page import OfficeProductsPage
from pages.luxury_page import LuxuryPage
from pages.climate_pledge_friendly_page import ClimatePledgeFriendlyPage
from pages.outlet_page import OutletPage
from pages.movies_tv_page import MoviesTvPage
from utils.friendly_report import (
    ReportCollector,
    TestRecord,
    human_title,
    marker_labels,
    readable_error,
    steps_from_item,
    story_why,
    write_report,
)


def _launch_browser(playwright):
    # Each xdist worker is its own process, so this session fixture is one
    # browser per worker. Chromium flags and BROWSER_CHANNEL do not apply
    # to Firefox or WebKit.
    launch_args = {
        "headless": settings.headless,
        "slow_mo": settings.slow_mo,
    }
    if settings.browser == "chromium":
        launch_args["args"] = ["--disable-blink-features=AutomationControlled"]
        if settings.browser_channel:
            launch_args["channel"] = settings.browser_channel
    browser_type = getattr(playwright, settings.browser)
    return browser_type.launch(**launch_args)


def _context_options(playwright) -> dict:
    options = browser_context_options(
        settings.device,
        settings.browser,
        playwright.devices,
    )
    options["ignore_https_errors"] = True
    return options


_TRACE_NAME = re.compile(r"[^A-Za-z0-9_.-]+")


def _trace_zip(test_name: str):
    """test-results/traces/<test-name>.<worker-id>.zip. xdist-safe."""
    worker = os.environ.get("PYTEST_XDIST_WORKER", "").strip() or "local"
    safe = _TRACE_NAME.sub("_", test_name).strip("._") or "test"
    return ROOT / "test-results" / "traces" / f"{safe}.{worker}.zip"


def _start_tracing(context) -> None:
    # A leftover trace from an interrupted test would make start() fail.
    try:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
    except PlaywrightError:
        context.tracing.stop()
        context.tracing.start(screenshots=True, snapshots=True, sources=True)


def _stop_tracing(context, test_name: str, *, failed: bool) -> None:
    path = _trace_zip(test_name)
    try:
        if failed:
            path.parent.mkdir(parents=True, exist_ok=True)
            context.tracing.stop(path=path)
            return
        context.tracing.stop()
    except PlaywrightError:
        # The browser can already be gone. Teardown should not hide the test result.
        return
    if path.is_file():
        path.unlink()


def _outcome_failed(node) -> bool:
    for phase in ("setup", "call"):
        report = getattr(node, f"rep_{phase}", None)
        if report is not None and report.failed:
            return True
    return False


@pytest.fixture(scope="session")
def browser_managed():
    # One browser for the run. Each test gets its own context so cookies,
    # the cart, and a bot flag do not leak into the next test.
    # If that browser dies, the next test launches a new one.
    (ROOT / "reports").mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        holder = {"playwright": playwright, "browser": _launch_browser(playwright)}
        yield holder
        browser = holder["browser"]
        if browser.is_connected():
            browser.close()


@pytest.fixture
def browser_context_managed(browser_managed):
    playwright = browser_managed["playwright"]
    browser = browser_managed["browser"]
    if not browser.is_connected():
        browser = _launch_browser(playwright)
        browser_managed["browser"] = browser
    context = browser.new_context(**_context_options(playwright))
    context.set_default_timeout(settings.default_timeout_ms)
    expect.set_options(timeout=settings.default_timeout_ms)
    try:
        yield context
    finally:
        context.close()


@pytest.fixture
def sb_page(browser_context_managed, request):
    context = browser_context_managed
    _start_tracing(context)
    page = context.new_page()
    request.node.page = page
    try:
        yield page
    finally:
        try:
            _stop_tracing(
                context,
                request.node.name,
                failed=_outcome_failed(request.node),
            )
        finally:
            page.close()


@pytest.fixture
def home_page(sb_page) -> HomePage:
    return HomePage(sb_page)


@pytest.fixture
def cart_page(sb_page) -> CartPage:
    return CartPage(sb_page)


@pytest.fixture
def logo_page(sb_page) -> LogoPage:
    return LogoPage(sb_page)


@pytest.fixture
def location_page(sb_page) -> LocationPage:
    return LocationPage(sb_page)


@pytest.fixture
def login_page(sb_page) -> LoginPage:
    return LoginPage(sb_page)


@pytest.fixture
def search_results_page(sb_page) -> SearchResultsPage:
    return SearchResultsPage(sb_page)


@pytest.fixture
def sell_page(sb_page) -> SellPage:
    return SellPage(sb_page)


@pytest.fixture
def software_page(sb_page) -> SoftwarePage:
    return SoftwarePage(sb_page)


@pytest.fixture
def sports_page(sb_page) -> SportsPage:
    return SportsPage(sb_page)


@pytest.fixture
def subscribe_save_page(sb_page) -> SubscribeSavePage:
    return SubscribeSavePage(sb_page)


@pytest.fixture
def tools_page(sb_page) -> ToolsPage:
    return ToolsPage(sb_page)


@pytest.fixture
def televisions_page(sb_page) -> TelevisionsPage:
    return TelevisionsPage(sb_page)


@pytest.fixture
def toys_page(sb_page) -> ToysPage:
    return ToysPage(sb_page)


@pytest.fixture
def video_games_page(sb_page) -> VideoGamesPage:
    return VideoGamesPage(sb_page)


@pytest.fixture
def pet_supplies_page(sb_page) -> PetSuppliesPage:
    return PetSuppliesPage(sb_page)


@pytest.fixture
def product_page(sb_page) -> ProductPage:
    return ProductPage(sb_page)


@pytest.fixture
def amazon_basics_page(sb_page) -> AmazonBasicsPage:
    return AmazonBasicsPage(sb_page)


@pytest.fixture
def amazon_custom_page(sb_page) -> AmazonCustomPage:
    return AmazonCustomPage(sb_page)


@pytest.fixture
def amazon_devices_page(sb_page) -> AmazonDevicesPage:
    return AmazonDevicesPage(sb_page)


@pytest.fixture
def amazon_kids_page(sb_page) -> AmazonKidsPage:
    return AmazonKidsPage(sb_page)


@pytest.fixture
def amazon_home_page(sb_page) -> AmazonHomePage:
    return AmazonHomePage(sb_page)


@pytest.fixture
def amazon_music_page(sb_page) -> AmazonMusicPage:
    return AmazonMusicPage(sb_page)


@pytest.fixture
def amazon_photos_page(sb_page) -> AmazonPhotosPage:
    return AmazonPhotosPage(sb_page)


@pytest.fixture
def amazon_second_chance_page(sb_page) -> AmazonSecondChancePage:
    return AmazonSecondChancePage(sb_page)


@pytest.fixture
def alexa_skills_page(sb_page) -> AlexaSkillsPage:
    return AlexaSkillsPage(sb_page)


@pytest.fixture
def appliances_page(sb_page) -> AppliancesPage:
    return AppliancesPage(sb_page)


@pytest.fixture
def arts_crafts_page(sb_page) -> ArtsCraftsPage:
    return ArtsCraftsPage(sb_page)


@pytest.fixture
def audible_page(sb_page) -> AudiblePage:
    return AudiblePage(sb_page)


@pytest.fixture
def automotive_page(sb_page) -> AutomotivePage:
    return AutomotivePage(sb_page)


@pytest.fixture
def baby_page(sb_page) -> BabyPage:
    return BabyPage(sb_page)


@pytest.fixture
def bestsellers_page(sb_page) -> BestSellersPage:
    return BestSellersPage(sb_page)


@pytest.fixture
def beauty_page(sb_page) -> BeautyPage:
    return BeautyPage(sb_page)


@pytest.fixture
def books_page(sb_page) -> BooksPage:
    return BooksPage(sb_page)


@pytest.fixture
def kindle_store_page(sb_page) -> KindleStorePage:
    return KindleStorePage(sb_page)


@pytest.fixture
def kindle_unlimited_page(sb_page) -> KindleUnlimitedPage:
    return KindleUnlimitedPage(sb_page)


@pytest.fixture
def coupons_page(sb_page) -> CouponsPage:
    return CouponsPage(sb_page)


@pytest.fixture
def camera_photo_page(sb_page) -> CameraPhotoPage:
    return CameraPhotoPage(sb_page)


@pytest.fixture
def cds_vinyl_page(sb_page) -> CDsVinylPage:
    return CDsVinylPage(sb_page)


@pytest.fixture
def apps_page(sb_page) -> AppsPage:
    return AppsPage(sb_page)


@pytest.fixture
def cell_phones_page(sb_page) -> CellPhonesPage:
    return CellPhonesPage(sb_page)


@pytest.fixture
def haul_page(sb_page) -> HaulPage:
    return HaulPage(sb_page)


@pytest.fixture
def handmade_page(sb_page) -> HandmadePage:
    return HandmadePage(sb_page)


@pytest.fixture
def pharmacy_page(sb_page) -> PharmacyPage:
    return PharmacyPage(sb_page)


@pytest.fixture
def computers_page(sb_page) -> ComputersPage:
    return ComputersPage(sb_page)


@pytest.fixture
def customer_service_page(sb_page) -> CustomerServicePage:
    return CustomerServicePage(sb_page)


@pytest.fixture
def deals_page(sb_page) -> DealsPage:
    return DealsPage(sb_page)


@pytest.fixture
def electronics_page(sb_page) -> ElectronicsPage:
    return ElectronicsPage(sb_page)


@pytest.fixture
def footer_page(sb_page) -> FooterPage:
    return FooterPage(sb_page)


@pytest.fixture
def legal_page(sb_page) -> LegalPage:
    return LegalPage(sb_page)


@pytest.fixture
def find_a_gift_page(sb_page) -> FindAGiftPage:
    return FindAGiftPage(sb_page)


@pytest.fixture
def gift_cards_page(sb_page) -> GiftCardsPage:
    return GiftCardsPage(sb_page)


@pytest.fixture
def garden_page(sb_page) -> GardenPage:
    return GardenPage(sb_page)


@pytest.fixture
def health_household_page(sb_page) -> HealthHouseholdPage:
    return HealthHouseholdPage(sb_page)


@pytest.fixture
def grocery_page(sb_page) -> GroceryPage:
    return GroceryPage(sb_page)


@pytest.fixture
def movers_and_shakers_page(sb_page) -> MoversAndShakersPage:
    return MoversAndShakersPage(sb_page)


@pytest.fixture
def most_gifted_page(sb_page) -> MostGiftedPage:
    return MostGiftedPage(sb_page)


@pytest.fixture
def most_wished_for_page(sb_page) -> MostWishedForPage:
    return MostWishedForPage(sb_page)


@pytest.fixture
def new_releases_page(sb_page) -> NewReleasesPage:
    return NewReleasesPage(sb_page)


@pytest.fixture
def registry_page(sb_page) -> RegistryPage:
    return RegistryPage(sb_page)


@pytest.fixture
def musical_instruments_page(sb_page) -> MusicalInstrumentsPage:
    return MusicalInstrumentsPage(sb_page)


@pytest.fixture
def office_products_page(sb_page) -> OfficeProductsPage:
    return OfficeProductsPage(sb_page)


@pytest.fixture
def outlet_page(sb_page) -> OutletPage:
    return OutletPage(sb_page)


@pytest.fixture
def climate_pledge_friendly_page(sb_page) -> ClimatePledgeFriendlyPage:
    return ClimatePledgeFriendlyPage(sb_page)


@pytest.fixture
def luxury_page(sb_page) -> LuxuryPage:
    return LuxuryPage(sb_page)


@pytest.fixture
def prime_page(sb_page) -> PrimePage:
    return PrimePage(sb_page)


@pytest.fixture
def clothing_page(sb_page) -> ClothingPage:
    return ClothingPage(sb_page)


@pytest.fixture
def collectibles_page(sb_page) -> CollectiblesPage:
    return CollectiblesPage(sb_page)


@pytest.fixture
def smart_home_page(sb_page) -> SmartHomePage:
    return SmartHomePage(sb_page)


@pytest.fixture
def industrial_page(sb_page) -> IndustrialPage:
    return IndustrialPage(sb_page)


@pytest.fixture
def prime_video_page(sb_page) -> PrimeVideoPage:
    return PrimeVideoPage(sb_page)


@pytest.fixture
def renewed_page(sb_page) -> RenewedPage:
    return RenewedPage(sb_page)


@pytest.fixture
def resale_page(sb_page) -> ResalePage:
    return ResalePage(sb_page)


@pytest.fixture
def trade_in_page(sb_page) -> TradeInPage:
    return TradeInPage(sb_page)


@pytest.fixture
def movies_tv_page(sb_page) -> MoviesTvPage:
    return MoviesTvPage(sb_page)


# Workers record results on the pytest report. The controller (or a run
# without xdist) copies those onto one collector and writes report.html.
_friendly_collector: ReportCollector | None = None
_is_xdist_worker = False


def pytest_addoption(parser):
    parser.addoption(
        "--device",
        default="desktop",
        help="Device profile: desktop (1280x720) or mobile (iPhone 14).",
    )


def pytest_configure(config):
    global _friendly_collector, _is_xdist_worker
    try:
        settings.device = normalize_device(config.getoption("--device"))
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    (ROOT / "reports").mkdir(exist_ok=True)
    _is_xdist_worker = hasattr(config, "workerinput")
    _friendly_collector = ReportCollector()
    config._friendly_report = _friendly_collector


def pytest_collection_modifyitems(config, items):
    if normalize_device(config.getoption("--device")) != "mobile":
        return
    skip = pytest.mark.skip(
        reason="desktop-only test does not run with --device mobile"
    )
    for item in items:
        if item.get_closest_marker("desktop_only"):
            item.add_marker(skip)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
    extras = getattr(report, "extras", [])
    screenshot_b64 = ""
    page = getattr(item, "page", None)
    if report.when == "call" and report.failed and page:
        try:
            screenshot_bytes = page.screenshot(timeout=5000)
            screenshot_b64 = base64.b64encode(screenshot_bytes).decode()
        except Exception:
            screenshot_b64 = ""
        else:
            try:
                import pytest_html

                extras.append(
                    pytest_html.extras.html(
                        f'<div><img src="data:image/png;base64,{screenshot_b64}" '
                        f'alt="screenshot" style="width:600px;border:2px solid red;" /></div>'
                    )
                )
            except Exception:
                pass
    report.extras = extras

    if report.when != "call":
        return
    file_name = ""
    if item.fspath:
        file_name = str(item.fspath.basename)
    # Travels with the report to the xdist controller. A worker-local list
    # would be dropped when that process exits.
    report.friendly_record = asdict(
        TestRecord(
            nodeid=item.nodeid,
            name=item.name,
            title=human_title(item.name),
            why=story_why(item),
            steps=steps_from_item(item),
            markers=marker_labels(item),
            outcome=report.outcome,
            duration_s=report.duration,
            stdout=report.capstdout or "",
            error=readable_error(report.longrepr) if report.failed else "",
            screenshot_b64=screenshot_b64,
            file_name=file_name,
        )
    )


def pytest_runtest_logreport(report):
    if _is_xdist_worker or _friendly_collector is None:
        return
    payload = getattr(report, "friendly_record", None)
    if not isinstance(payload, dict):
        return
    _friendly_collector.add(TestRecord(**payload))


def pytest_sessionfinish(session, exitstatus):
    if _is_xdist_worker or _friendly_collector is None:
        return
    _friendly_collector.records.sort(key=lambda record: record.nodeid)
    write_report(
        _friendly_collector,
        ROOT / "reports" / "report.html",
        browser=settings.browser,
    )
