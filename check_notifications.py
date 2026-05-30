import os
import sys
import io
import time
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding to avoid console print crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def check_notifications():
    notifications_url = "https://www.linkedin.com/notifications/"
    print("\n--- Checking LinkedIn General Notifications ---")
    
    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        
        # Verify Session
        print("Checking session validity...")
        try:
            page.goto("https://www.linkedin.com/", wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
        time.sleep(2)
        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] Session expired. Please run 'python auth.py' to log in.")
            context.close()
            return
            
        print(f"Navigating to Notifications: {notifications_url}")
        try:
            page.goto(notifications_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(5)
        
        browser_utils.take_screenshot(page, "linkedin_notifications")
        
        # Extract notification items
        notifications = page.locator(".nt-card, [class*='nt-card']").all()
        print(f"Found {len(notifications)} notifications on page.")
        
        for idx, notify in enumerate(notifications[:10]): # Read top 10 notifications
            try:
                text_elem = notify.locator(".nt-card__text, [class*='nt-card__text'], .nt-card__text-content").first
                text = text_elem.inner_text().strip() if text_elem.is_visible(timeout=500) else "N/A"
                
                time_elem = notify.locator(".nt-card__time-ago, [class*='time-ago']").first
                time_ago = time_elem.inner_text().strip() if time_elem.is_visible(timeout=500) else "N/A"
                
                # Format printed output
                clean_text = text.replace('\n', ' ')
                print(f"{idx+1}. ({time_ago}) {clean_text}")
            except Exception:
                continue
                
        context.close()
        print("Notifications check completed.\n")

if __name__ == "__main__":
    check_notifications()
