"""Playwright against Django's live test server. No product code.

Each test runs its browser steps in a thread of their own: Playwright's sync API keeps an event
loop running, and Django refuses database calls from a thread that has one. The test's own thread
sets up the data and reads it back.
"""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import TypeVar

from axe_playwright_python.sync_playwright import Axe
from django.conf import settings
from django.test import Client, LiveServerTestCase, tag
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from accounts.models import User

T = TypeVar("T")
BROWSERS = ("chromium", "firefox", "webkit")
WIDTHS = (390, 1280)


@tag("e2e")
class BrowserTestCase(LiveServerTestCase):
    def session_cookie(self, user: User) -> dict[str, str]:
        client = Client()  # one client per session: a second login on one client ends the first
        client.force_login(user)
        name = settings.SESSION_COOKIE_NAME
        return {"name": name, "value": client.cookies[name].value, "url": self.live_server_url}

    def in_browser(self, steps: Callable[[Playwright], T]) -> T:
        def run() -> T:
            with sync_playwright() as playwright:
                return steps(playwright)

        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(run).result()


def open_page(browser: Browser, cookie: dict[str, str], width: int) -> tuple[BrowserContext, Page]:
    context = browser.new_context(viewport={"width": width, "height": 900})
    context.add_cookies([cookie])  # type: ignore[list-item]
    return context, context.new_page()


def layout_problems(page: Page, width: int) -> list[str]:
    """Sideways scrolling, buttons under 44 px at phone width, and axe-core violations."""
    problems = []
    scroll = page.evaluate("document.documentElement.scrollWidth")
    if scroll > width:
        problems.append(f"page is {scroll}px wide at {width}")
    if width <= 390:
        for box in page.locator("button:visible, .btn:visible").all():
            size = box.bounding_box()
            if size and size["height"] < 44:
                problems.append(f"button {box.inner_text()!r} is {size['height']}px tall")
    results = Axe().run(page)
    if results.violations_count:
        problems.append(results.generate_report())
    return problems
