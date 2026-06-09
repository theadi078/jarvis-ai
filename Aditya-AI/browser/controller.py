"""
============================================================
Aditya AI — Browser Controller
Open URLs, search Google/YouTube, read web content.
Uses webbrowser for simple tasks, Selenium for advanced.
============================================================
"""

import webbrowser
import subprocess
from urllib.parse import quote_plus
from loguru import logger
import config


class BrowserController:
    """Control web browsers and automate web tasks."""

    # ── Simple Browser Opening ────────────────────────────────

    @staticmethod
    def open_url(url: str) -> bool:
        """Open a URL in the default browser."""
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        try:
            webbrowser.open(url)
            logger.info(f"Opened URL: {url}")
            return True
        except Exception as e:
            logger.error(f"Open URL error: {e}")
            return False

    @staticmethod
    def google_search(query: str) -> bool:
        """Search Google for a query."""
        url = f"https://www.google.com/search?q={quote_plus(query)}"
        return BrowserController.open_url(url)

    @staticmethod
    def youtube_search(query: str) -> bool:
        """Search YouTube for a query."""
        url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
        return BrowserController.open_url(url)

    @staticmethod
    def open_gmail() -> bool:
        return BrowserController.open_url("https://mail.google.com")

    @staticmethod
    def open_chatgpt() -> bool:
        return BrowserController.open_url("https://chat.openai.com")

    @staticmethod
    def open_github() -> bool:
        return BrowserController.open_url("https://github.com")

    @staticmethod
    def open_youtube() -> bool:
        return BrowserController.open_url("https://www.youtube.com")

    # ── Web Content ───────────────────────────────────────────

    @staticmethod
    def read_webpage(url: str) -> str:
        """Fetch and extract readable text from a webpage."""
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        try:
            import requests
            from bs4 import BeautifulSoup

            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # Remove scripts, styles, nav
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()

            text = soup.get_text(separator="\n", strip=True)
            # Clean up excessive newlines
            import re
            text = re.sub(r"\n{3,}", "\n\n", text)
            return text[:3000]  # Limit to 3000 chars
        except Exception as e:
            return f"Could not read webpage: {e}"

    @staticmethod
    def summarize_webpage(url: str, ai_provider) -> str:
        """Fetch a webpage and summarize it with AI."""
        content = BrowserController.read_webpage(url)
        if content.startswith("Could not"):
            return content

        messages = [
            {"role": "system", "content": "You are a helpful assistant. Summarize the following webpage content concisely."},
            {"role": "user", "content": f"Summarize this webpage:\n\n{content}"},
        ]
        summary = ai_provider.chat(messages)
        return f"📄 Summary of {url}:\n\n{summary}"

    @staticmethod
    def download_file(url: str, destination: str = None) -> str:
        """Download a file from a URL."""
        from pathlib import Path
        if not destination:
            filename = url.split("/")[-1] or "download"
            destination = str(config.DOWNLOADS_PATH / filename)

        try:
            import requests
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()

            with open(destination, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            logger.info(f"Downloaded: {destination}")
            return f"✅ Downloaded to: {destination}"
        except Exception as e:
            return f"Download failed: {e}"

    # ── Advanced Selenium (for complex automation) ────────────

    @staticmethod
    def get_selenium_driver():
        """Get a Selenium WebDriver instance."""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.options import Options

            options = Options()
            if config.HEADLESS_BROWSER:
                options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options,
            )
            return driver
        except Exception as e:
            logger.error(f"Selenium driver error: {e}")
            return None

    @staticmethod
    def selenium_search_and_read(query: str) -> str:
        """Use Selenium to search Google and read first result."""
        driver = BrowserController.get_selenium_driver()
        if not driver:
            return BrowserController.google_search(query) and "Opened Google search."

        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            import time

            driver.get("https://www.google.com")
            search_box = driver.find_element(By.NAME, "q")
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)
            time.sleep(2)

            # Get first result
            results = driver.find_elements(By.CSS_SELECTOR, "div.g a")
            if results:
                first_url = results[0].get_attribute("href")
                driver.get(first_url)
                time.sleep(2)
                text = driver.find_element(By.TAG_NAME, "body").text[:2000]
                driver.quit()
                return f"Result from search '{query}':\n{text}"

            driver.quit()
            return f"Search completed for: {query}"
        except Exception as e:
            try:
                driver.quit()
            except Exception:
                pass
            return f"Selenium search error: {e}"
