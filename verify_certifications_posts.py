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

# Pre-discovered user profile URL from the previous step
PROFILE_URL = "https://www.linkedin.com/in/harshal-h-31604845/"

def verify_certs_and_posts():
    certifications_url = f"{PROFILE_URL.rstrip('/')}/details/certifications/"
    activity_url = f"{PROFILE_URL.rstrip('/')}/recent-activity/all/"
    
    print("\n--- Starting Certifications and Posts Verification ---")
    print(f"Target profile: {PROFILE_URL}")
    
    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        
        # Verify Session
        print("Checking session validity...")
        page.goto("https://www.linkedin.com/")
        time.sleep(2)
        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] Session expired. Please run 'python auth.py' to log in.")
            context.close()
            return
            
        # 1. Scrape Certifications
        print(f"Navigating to Certifications: {certifications_url}")
        try:
            page.goto(certifications_url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            print("[INFO] Navigation timeout reached for certifications page, continuing...")
        time.sleep(5)
        
        cert_screenshot = browser_utils.take_screenshot(page, "linkedin_certifications")
        
        # Scrape certification list items
        # LinkedIn details page lists items inside list elements
        cert_details = []
        try:
            cert_items = page.locator("li.pvs-list__paged-list-item, div.pvs-entity").all()
            print(f"Found {len(cert_items)} certification layout blocks.")
            
            for item in cert_items[:10]: # Scrape up to top 10 certifications
                try:
                    # Look for title span
                    title_elem = item.locator("span[aria-hidden='true']").first
                    if title_elem.is_visible(timeout=1000):
                        title = title_elem.inner_text().strip()
                        # Get metadata (issuing org, date)
                        meta_elem = item.locator("span.t-14.t-normal span[aria-hidden='true']").all()
                        org = meta_elem[0].inner_text().strip() if len(meta_elem) > 0 else "N/A"
                        date = meta_elem[1].inner_text().strip() if len(meta_elem) > 1 else "N/A"
                        
                        cert_details.append({
                            "title": title,
                            "organization": org,
                            "date": date
                        })
                except Exception:
                    continue
        except Exception as e:
            print(f"[WARNING] Could not parse certifications list text: {e}")

        # 2. Scrape Recent Activity/Posts
        print(f"Navigating to Recent Activity: {activity_url}")
        try:
            page.goto(activity_url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            print("[INFO] Navigation timeout reached for activity page, continuing...")
        time.sleep(5)
        
        activity_screenshot = browser_utils.take_screenshot(page, "linkedin_activity")
        
        posts_details = []
        try:
            # Locate post container elements
            post_items = page.locator(".feed-shared-update-v2, article").all()
            print(f"Found {len(post_items)} activity feed updates.")
            
            for item in post_items[:3]: # Scrape top 3 posts
                try:
                    text_elem = item.locator(".feed-shared-update-v2__description, .break-words").first
                    if text_elem.is_visible(timeout=1000):
                        text = text_elem.inner_text().strip()
                        # Clean and truncate text for display
                        truncated_text = text if len(text) < 150 else text[:147] + "..."
                        
                        # Extract engagement counts if visible
                        reactions = "0"
                        react_elem = item.locator(".social-details-social-counts__social-action-bubble, .social-details-social-counts__reactions-count").first
                        if react_elem.is_visible(timeout=500):
                            reactions = react_elem.inner_text().strip()
                            
                        posts_details.append({
                            "text": truncated_text,
                            "engagement": reactions
                        })
                except Exception:
                    continue
        except Exception as e:
            print(f"[WARNING] Could not parse posts list text: {e}")
            
        context.close()
        
        # 3. Append findings to the main review report
        report_file = os.path.join(config.BASE_DIR, "profile_review_report.md")
        with open(report_file, "a", encoding="utf-8") as f:
            f.write("\n---\n\n")
            f.write("## 🏆 Verified Licenses & Certifications\n\n")
            if cert_details:
                for cert in cert_details:
                    f.write(f"- **{cert['title']}** - *{cert['organization']}* ({cert['date']})\n")
            else:
                f.write("*Could not auto-extract list text. Please refer to visual verification screenshot below.*\n")
            f.write(f"\n📸 **Certification Screenshot**: {cert_screenshot}\n\n")
            
            f.write("## 📢 Recent Posts & Activity\n\n")
            if posts_details:
                for idx, post in enumerate(posts_details):
                    f.write(f"### Post {idx+1}\n")
                    f.write(f"> {post['text']}\n\n")
                    f.write(f"*Engagement/Reactions*: {post['engagement']}\n\n")
            else:
                f.write("*Could not auto-extract list text. Please refer to visual verification screenshot below.*\n")
            f.write(f"\n📸 **Activity Screenshot**: {activity_screenshot}\n\n")
            
        print("\n================ VERIFICATION DONE ================")
        print(f"Certifications screenshot: {cert_screenshot}")
        print(f"Activity screenshot:       {activity_screenshot}")
        print(f"Appended findings to:      {report_file}")
        print("===================================================\n")

if __name__ == "__main__":
    verify_certs_and_posts()
