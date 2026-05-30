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

def check_inbox_messages():
    messaging_url = "https://www.linkedin.com/messaging/"
    print("\n--- Checking LinkedIn Messaging Inbox ---")
    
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
            
        print(f"Navigating to Messaging Inbox: {messaging_url}")
        try:
            page.goto(messaging_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(5)
        
        browser_utils.take_screenshot(page, "linkedin_messaging_inbox")
        
        # Extract recent conversation cards
        conversations = page.locator(".msg-conversation-listitem, [class*='convo-item'], .msg-conversation-card").all()
        print(f"Found {len(conversations)} active conversation threads.")
        
        unread_count = 0
        
        for idx, convo in enumerate(conversations[:10]): # Look at top 10 messages
            try:
                # Extract sender name
                sender_elem = convo.locator(".msg-conversation-listitem__participant-names, [class*='participant-name']").first
                sender = sender_elem.inner_text().strip() if sender_elem.is_visible(timeout=500) else "Unknown Participant"
                
                # Extract last message snippet
                msg_elem = convo.locator(".msg-conversation-card__message-snippet, [class*='message-snippet']").first
                snippet = msg_elem.inner_text().strip() if msg_elem.is_visible(timeout=500) else "N/A"
                
                # Check if thread is unread (usually has bold typography or unread classes/elements)
                is_unread = False
                unread_indicator = convo.locator(".msg-conversation-card__unread-count, [class*='unread-count'], .msg-conversation-card__unread-badge").first
                if unread_indicator.is_visible(timeout=500):
                    is_unread = True
                    unread_count += 1
                
                status = "[UNREAD] ★" if is_unread else "[READ]"
                print(f"{idx+1}. {status} {sender}: {snippet}")
            except Exception:
                continue
                
        print(f"\nInbox check complete. Unread conversations: {unread_count}\n")
        context.close()

if __name__ == "__main__":
    check_inbox_messages()
