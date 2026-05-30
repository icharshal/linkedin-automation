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

def check_pending_invites():
    invitation_url = "https://www.linkedin.com/mynetwork/invitation-manager/"
    print("\n--- Checking Pending LinkedIn Network Invitations ---")
    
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
            
        print(f"Navigating to Invitation Manager: {invitation_url}")
        try:
            page.goto(invitation_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(5)
        
        browser_utils.take_screenshot(page, "linkedin_network_invitations")
        
        # Extract pending invites
        # LinkedIn lists incoming invites inside list items with specific class selectors
        invites = page.locator(".invitation-card, li.pvs-list__paged-list-item").all()
        # If class matches fail, look for elements containing 'Accept' buttons
        if not invites:
            invites = page.locator("div.invitation-card").all()
            
        print(f"Found {len(invites)} pending invitations.")
        
        for idx, invite in enumerate(invites):
            try:
                # Extract inviter name
                name_elem = invite.locator(".invitation-card__title, .member-name, a.ember-view").first
                name = name_elem.inner_text().strip() if name_elem.is_visible(timeout=500) else "Unknown User"
                
                # Extract inviter headline / subtitle
                headline_elem = invite.locator(".invitation-card__subtitle, .member-headline").first
                headline = headline_elem.inner_text().strip() if headline_elem.is_visible(timeout=500) else "N/A"
                
                print(f"{idx+1}. {name} - {headline}")
            except Exception:
                continue
                
        context.close()
        print("Network check completed.\n")

if __name__ == "__main__":
    check_pending_invites()
