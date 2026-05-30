import time
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

def check_or_login():
    print("Initializing Playwright browser context...")
    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p)
        page = context.pages[0] if context.pages else context.new_page()
        
        print("Navigating to LinkedIn homepage...")
        page.goto("https://www.linkedin.com/")
        
        # Check if already logged in (look for elements of the feed page or global navigation bar)
        time.sleep(3)
        
        # If we see search bar or navigation container, we are logged in.
        is_logged_in = False
        feed_selectors = [
            ".global-nav",
            "#global-nav-search",
            "div.feed-identity-module",
            "[data-global-nav-item='home']"
        ]
        
        for selector in feed_selectors:
            try:
                if page.locator(selector).first.is_visible(timeout=2000):
                    is_logged_in = True
                    break
            except Exception:
                continue
                
        if is_logged_in:
            print("[SUCCESS] Already logged in to LinkedIn!")
            browser_utils.take_screenshot(page, "linkedin_already_logged_in")
            context.close()
            return
            
        print("[INFO] Not logged in. Please log in manually in the opened browser window.")
        print("[INFO] Waiting for you to complete login... (Timeout: 5 minutes)")
        
        # Wait up to 5 minutes for the user to log in
        login_timeout = 300
        start_time = time.time()
        
        while time.time() - start_time < login_timeout:
            # Check if any of the logged-in indicators are present now
            logged_in_now = False
            for selector in feed_selectors:
                try:
                    if page.locator(selector).first.is_visible(timeout=1000):
                        logged_in_now = True
                        break
                except Exception:
                    continue
            
            if logged_in_now:
                print("[SUCCESS] Login detected! Saving session profile...")
                time.sleep(2)  # Let pages/cookies finish loading
                browser_utils.take_screenshot(page, "linkedin_logged_in_success")
                context.close()
                return
                
            time.sleep(2)
            
        print("[ERROR] Login timed out. Please try again.")
        context.close()

if __name__ == "__main__":
    check_or_login()
