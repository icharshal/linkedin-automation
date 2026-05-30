import os
import sys
import time
from playwright.sync_api import sync_playwright, Playwright, BrowserContext
import linkedin_config as config

def get_browser_context(playwright: Playwright, headless: bool = config.HEADLESS) -> BrowserContext:
    """Launches Playwright using a persistent browser context."""
    user_data_dir = config.CHROME_PROFILE_DIR
    
    # Define browser arguments to mimic a genuine user session
    args = [
        "--disable-blink-features=AutomationControlled",
        "--no-sandbox",
        "--disable-infobars",
        "--window-position=0,0",
    ]
    
    context = playwright.chromium.launch_persistent_context(
        user_data_dir,
        headless=headless,
        user_agent=config.USER_AGENT,
        viewport={"width": 1280, "height": 800},
        args=args,
        slow_mo=100
    )
    
    # Set default timeout
    context.set_default_timeout(config.DEFAULT_TIMEOUT)
    
    # Extra stealth overrides to hide playwright characteristics
    page = context.pages[0] if context.pages else context.new_page()
    page.evaluate("() => { Object.defineProperty(navigator, 'webdriver', { get: () => undefined }); }")
    
    return context

def take_screenshot(page, name: str):
    """Utility to take screenshots and save to a screenshots folder."""
    screenshots_dir = os.path.join(config.BASE_DIR, "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    filename = f"{name}_{int(time.time())}.png"
    filepath = os.path.join(screenshots_dir, filename)
    page.screenshot(path=filepath)
    print(f"Screenshot captured: {filepath}")
    return filepath
