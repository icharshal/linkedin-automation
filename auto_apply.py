import os
import sys
import io
import time
import argparse
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding to avoid console print crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def easy_apply_job(job_url: str):
    print(f"\n--- Initiating LinkedIn Easy Apply ---")
    print(f"Target Job URL: {job_url}\n")
    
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
            return "Error: Session expired. Run auth.py first."
            
        print("Navigating to job posting page...")
        try:
            page.goto(job_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(5)
        
        browser_utils.take_screenshot(page, "apply_step_0_job_page")
        
        # Locate the "Easy Apply" button using robust fallback selectors
        apply_btn = None
        for selector in [
            "button.jobs-apply-button",
            ".jobs-apply-button",
            "button:has-text('Easy Apply')",
            "span:has-text('Easy Apply')",
            "[aria-label*='Easy Apply']"
        ]:
            try:
                el = page.locator(selector).first
                if el.is_visible(timeout=1000):
                    apply_btn = el
                    break
            except Exception:
                continue
                
        if not apply_btn:
            print("[ERROR] 'Easy Apply' button not found or already applied for this job.")
            browser_utils.take_screenshot(page, "apply_failed_no_button")
            context.close()
            return "Error: Easy Apply button not found or already applied."
            
        print("Clicking 'Easy Apply' button...")
        apply_btn.click()
        time.sleep(3)
        
        # Step through the application modal pages
        step = 1
        max_steps = 8
        success = False
        
        while step <= max_steps:
            browser_utils.take_screenshot(page, f"apply_step_{step}_modal")
            
            # Check if "Submit application" button is visible
            submit_btn = page.locator("button:has-text('Submit application'), button[aria-label*='Submit']").first
            if submit_btn.is_visible(timeout=1000):
                print(f"[Step {step}] 'Submit application' button found! Submitting...")
                submit_btn.click()
                time.sleep(4)
                browser_utils.take_screenshot(page, "apply_success_submitted")
                print("[SUCCESS] Application submitted successfully!")
                success = True
                break
                
            # Check if "Next" or "Review" button is visible to proceed
            next_btn = page.locator("button:has-text('Next'), button:has-text('Review'), button[aria-label*='Next']").first
            if next_btn.is_visible(timeout=1000):
                print(f"[Step {step}] Proceeding to next step...")
                
                # Check for mandatory unanswered radio/input questions on screen
                # Usually we let Playwright try clicking next. If it hangs, we notify the user.
                next_btn.click()
                time.sleep(2.5)
                step += 1
            else:
                print(f"[Step {step}] No progress button (Next/Submit) detected. Form might require manual inputs.")
                break
                
        context.close()
        if success:
            return "Success: Job application submitted successfully!"
        else:
            return "Failed: Form requires manual inputs or failed to navigate application steps."

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LinkedIn Easy Apply Automator")
    parser.add_argument("--url", type=str, required=True, help="LinkedIn Job View URL")
    args = parser.parse_args()
    
    result = easy_apply_job(args.url)
    print(result)
