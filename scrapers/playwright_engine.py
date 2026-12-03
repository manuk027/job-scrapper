from __future__ import annotations

import logging
import re
from typing import Optional, Dict, Any, Callable, List
from playwright.sync_api import sync_playwright, Browser, Page, BrowserContext, TimeoutError as PlaywrightTimeoutError

logger = logging.getLogger(__name__)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

DEFAULT_VIEWPORT = {"width": 1280, "height": 800}

DEFAULT_BROWSER_ARGS = [
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-dev-shm-usage",
    "--disable-blink-features=AutomationControlled",
    "--disable-gpu",
]


class PlaywrightEngine:
    """
    Playwright headless browser engine for dynamic, JS-rendered web scraping.
    Handles browser lifecycle, anti-detection flags, selector waiting, and error recovery.
    """

    @staticmethod
    def is_available() -> bool:
        """Checks if Playwright is installed and executable."""
        try:
            import playwright
            return True
        except ImportError:
            return False

    @staticmethod
    def fetch_rendered_html(
        url: str,
        wait_selector: Optional[str] = None,
        wait_network_idle: bool = False,
        timeout_ms: int = 15000,
        extra_headers: Optional[Dict[str, str]] = None,
        scroll_down: bool = False,
    ) -> Optional[str]:
        """
        Navigates to a URL with headless Chromium, waits for specified selector or network idle,
        optionally scrolls down to trigger lazy loading, and returns the full rendered HTML.
        """
        if not url or not url.startswith("http"):
            return None

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=DEFAULT_BROWSER_ARGS
                )
                context = browser.new_context(
                    user_agent=DEFAULT_USER_AGENT,
                    viewport=DEFAULT_VIEWPORT,
                    extra_http_headers=extra_headers or {},
                    locale="en-US"
                )
                page = context.new_page()

                # Anti-detection stealth override
                page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                    window.chrome = { runtime: {} };
                """)

                wait_until = "networkidle" if wait_network_idle else "domcontentloaded"
                try:
                    page.goto(url, wait_until=wait_until, timeout=timeout_ms)
                except PlaywrightTimeoutError:
                    logger.debug(f"Timeout loading {url}, attempting to extract current DOM anyway")

                if wait_selector:
                    try:
                        page.wait_for_selector(wait_selector, timeout=min(5000, timeout_ms))
                    except Exception:
                        logger.debug(f"Selector {wait_selector} not found within timeout on {url}")

                if scroll_down:
                    page.evaluate("window.scrollBy(0, window.innerHeight * 2);")
                    page.wait_for_timeout(500)

                html = page.content()
                browser.close()
                return html
        except Exception as e:
            logger.error(f"Playwright error fetching {url}: {e}")
            return None

    @staticmethod
    def execute_on_page(
        url: str,
        handler: Callable[[Page], Any],
        wait_selector: Optional[str] = None,
        timeout_ms: int = 15000,
    ) -> Any:
        """
        Executes a custom extraction handler callback directly on the Playwright Page object.
        """
        if not url or not url.startswith("http"):
            return None

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=DEFAULT_BROWSER_ARGS
                )
                context = browser.new_context(
                    user_agent=DEFAULT_USER_AGENT,
                    viewport=DEFAULT_VIEWPORT,
                    locale="en-US"
                )
                page = context.new_page()
                page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                """)

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                except PlaywrightTimeoutError:
                    pass

                if wait_selector:
                    try:
                        page.wait_for_selector(wait_selector, timeout=min(5000, timeout_ms))
                    except Exception:
                        pass

                result = handler(page)
                browser.close()
                return result
        except Exception as e:
            logger.error(f"Playwright error during execute_on_page for {url}: {e}")
            return None
