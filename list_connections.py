import os
import sys
import io
import time
import csv
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding to avoid console print crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def scrape_connections():
    connections_url = "https://www.linkedin.com/mynetwork/invite-connect/connections/"
    print("\n--- Scraping LinkedIn Connections ---")
    
    connections_list = []
    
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
            
        print(f"Navigating to Connections Manager: {connections_url}")
        try:
            page.goto(connections_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(5)
        
        browser_utils.take_screenshot(page, "linkedin_connections_list")
        
        print("Scrolling connections list page...")
        # Scroll down in increments to trigger lazy loads
        for scroll_step in range(6):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(2)
            
        # Find all profile links on the page (matching /in/)
        all_links = page.locator("a[href*='/in/']").all()
        print(f"Scanning {len(all_links)} profile links on the page...")
        
        for link in all_links:
            try:
                href = link.get_attribute("href")
                if not href:
                    continue
                    
                # Clean profile URL
                if href.startswith("/"):
                    profile_url = "https://www.linkedin.com" + href
                else:
                    profile_url = href
                profile_url = profile_url.split("?")[0].rstrip("/")
                
                # Filter out generic nav links, own profile, and duplicates
                text = link.inner_text().strip()
                if not text or len(text) < 2 or "view profile" in text.lower() or "me" in text.lower():
                    continue
                if profile_url in [c["profile_link"] for c in connections_list]:
                    continue
                # Skip own profile URL if matched
                if "harshal-h-" in profile_url:
                    continue
                    
                # The text is the connection's name!
                name = text.split("\n")[0]
                
                # Find the headline/occupation by looking at the parent/sibling elements
                headline = "N/A"
                try:
                    # Look at the parent element of the link, and search for description text
                    parent = link.locator("xpath=..")
                    # Try going up a few levels to find the text details block
                    for depth in range(3):
                        parent_text = parent.inner_text()
                        lines = [line.strip() for line in parent_text.split("\n") if line.strip()]
                        if len(lines) > 1:
                            # Usually name is line 0, occupation is line 1, connection date is line 2
                            for line in lines:
                                if line != name and "Connected on" not in line and len(line) > 3:
                                    headline = line
                                    break
                            if headline != "N/A":
                                break
                        parent = parent.locator("xpath=..")
                except Exception:
                    pass
                    
                connections_list.append({
                    "name": name,
                    "headline": headline,
                    "profile_link": profile_url
                })
                
                idx = len(connections_list)
                if idx <= 20:
                    print(f"{idx}. {name} - {headline}")
                    
            except Exception:
                continue
                
        context.close()
        
    # Export to CSV
    csv_file = os.path.join(config.BASE_DIR, "linkedin_connections.csv")
    with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "headline", "profile_link"])
        writer.writeheader()
        writer.writerows(connections_list)
        
    print(f"\n[SUCCESS] Completed connections scrape. Total: {len(connections_list)}")
    print(f"Saved connection records to: {csv_file}\n")

if __name__ == "__main__":
    scrape_connections()
