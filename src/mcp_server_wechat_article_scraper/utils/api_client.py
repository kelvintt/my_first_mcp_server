import asyncio
import os
from playwright.async_api import async_playwright, Page, BrowserContext
from typing import Optional

class BrowserClient:
    def __init__(self, browser_path: Optional[str] = None):
        self.browser_path = browser_path
        self._browser = None
        self._context = None

    async def _launch_browser(self):
        if self._browser is None:
            self.playwright = await async_playwright().start()
            launch_options = {"headless": True}
            if self.browser_path:
                launch_options["executable_path"] = self.browser_path
            
            # Try to launch chromium, if not available, try firefox, then webkit
            try:
                self._browser = await self.playwright.chromium.launch(**launch_options)
            except Exception:
                try:
                    self._browser = await self.playwright.firefox.launch(**launch_options)
                except Exception:
                    self._browser = await self.playwright.webkit.launch(**launch_options)

    async def get_context(self) -> BrowserContext:
        if self._context is None:
            await self._launch_browser()
            self._context = await self._browser.new_context()
        return self._context

    async def get_page(self) -> Page:
        context = await self.get_context()
        return await context.new_page()

    async def close(self):
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None

    async def scrape_page(self, url: str) -> str:
        page = None
        try:
            page = await self.get_page()
            await page.goto(url, wait_until="networkidle")
            content = await page.content()
            return content
        finally:
            if page:
                await page.close()

# Example Usage (for testing)
async def main():
    browser_client = BrowserClient()
    try:
        html_content = await browser_client.scrape_page("https://www.baidu.com")
        print(f"Scraped content length: {len(html_content)}")
    finally:
        await browser_client.close()

if __name__ == "__main__":
    asyncio.run(main())