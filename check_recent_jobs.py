import argparse
import csv
import os
import time
import urllib.parse
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

def search_recent_jobs(keyword: str, location: str, pages_to_scan: int, age_days: int):
    # Map age in days to LinkedIn f_TPR parameter
    # Past 24 hours: r86400, Past week: r604800, Past month: r2592000
    if age_days <= 1:
        tpr_value = "r86400"
        age_label = "Past 24 Hours"
    elif age_days <= 7:
        tpr_value = "r604800"
        age_label = "Past Week"
    else:
        tpr_value = "r2592000"
        age_label = "Past Month"

    encoded_keyword = urllib.parse.quote(keyword)
    encoded_location = urllib.parse.quote(location)
    
    # Base search URL
    search_url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_keyword}&location={encoded_location}&f_TPR={tpr_value}"
    
    print(f"\n--- Initiating LinkedIn Job Scan ---")
    print(f"Keyword:      {keyword}")
    print(f"Location:     {location}")
    print(f"Posting Age:  {age_label}")
    print(f"Pages Limit:  {pages_to_scan}\n")

    jobs_found = []

    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p)
        page = context.pages[0] if context.pages else context.new_page()
        
        print("Checking session authentication...")
        try:
            page.goto("https://www.linkedin.com/", wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
        time.sleep(2)
        
        # Verify login
        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] You are not authenticated. Please run 'python auth.py' to login first.")
            context.close()
            return
            
        print("Authenticated successfully. Navigating to job search...")
        try:
            page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            print("[INFO] Navigation reached timeout limit, continuing anyway...")
        time.sleep(4)
        
        for current_page in range(1, pages_to_scan + 1):
            print(f"Scanning Page {current_page}...")
            
            # Scroll down the jobs list to trigger lazy loading of cards
            # The list is usually inside a container like '.jobs-search-results-list'
            try:
                list_container = page.locator(".jobs-search-results-list")
                if list_container.is_visible(timeout=3000):
                    # Scroll container down in increments
                    for i in range(5):
                        list_container.evaluate(f"el => el.scrollTop = el.scrollHeight * {i/4}")
                        time.sleep(0.5)
            except Exception:
                # Fallback to scroll the window
                for i in range(4):
                    page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {i/3})")
                    time.sleep(0.5)
            
            # Select job card list items
            # Common LinkedIn selectors for job list items and details:
            # - Card container: div.job-card-container
            # - Title: a.job-card-list__title
            # - Company: .job-card-container__company-link or .job-card-container__primary-description
            
            cards = page.locator("div.job-card-container").all()
            if not cards:
                # Try fallback selector
                cards = page.locator(".jobs-search-results__list-item").all()
                
            print(f"Found {len(cards)} job cards on page {current_page}.")
            
            for index, card in enumerate(cards):
                try:
                    # Robust Title Selector
                    title_elem = None
                    for sel in ["a.job-card-list__title", "a.job-card-container__link", "a[href*='/jobs/view/']", ".artdeco-entity-lockup__title a"]:
                        try:
                            el = card.locator(sel).first
                            if el.is_visible(timeout=200):
                                title_elem = el
                                break
                        except Exception:
                            continue
                            
                    if not title_elem:
                        continue
                        
                    title = title_elem.inner_text().strip()
                    link = title_elem.get_attribute("href")
                    if link and not link.startswith("https://"):
                        link = "https://www.linkedin.com" + link
                    if link:
                        link = link.split("?")[0]
                        
                    # Robust Company Selector
                    company = "N/A"
                    for sel in [".job-card-container__company-name", ".job-card-container__primary-description", ".artdeco-entity-lockup__subtitle", "span.job-card-container__primary-description"]:
                        try:
                            el = card.locator(sel).first
                            if el.is_visible(timeout=200):
                                company = el.inner_text().strip()
                                break
                        except Exception:
                            continue
                    
                    # Robust Location Selector
                    loc = "N/A"
                    for sel in [".job-card-container__metadata-item", ".job-card-container__metadata-wrapper li", ".artdeco-entity-lockup__caption", "li.job-card-container__metadata-item"]:
                        try:
                            el = card.locator(sel).first
                            if el.is_visible(timeout=200):
                                loc = el.inner_text().strip()
                                break
                        except Exception:
                            continue
                    
                    jobs_found.append({
                        "title": title,
                        "company": company,
                        "location": loc,
                        "link": link
                    })
                    
                except Exception as e:
                    continue
            
            # Try to click next page button
            next_button = page.locator(f"button[aria-label='Page {current_page + 1}']")
            if next_button.is_visible(timeout=2000):
                next_button.click()
                time.sleep(4)
            else:
                print("No more pages available.")
                break
                
        browser_utils.take_screenshot(page, "job_search_results")
        context.close()

    # Save to CSV
    csv_file = os.path.join(config.BASE_DIR, "linkedin_jobs.csv")
    with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "company", "location", "link"])
        writer.writeheader()
        writer.writerows(jobs_found)
        
    print(f"\n[SUCCESS] Completed scan. Total Jobs extracted: {len(jobs_found)}")
    print(f"Results saved to: {csv_file}\n")
    
    # Print sample outputs
    for i, job in enumerate(jobs_found[:5]):
        print(f"{i+1}. {job['title']} at {job['company']} ({job['location']})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LinkedIn Recent Jobs Checker")
    parser.add_argument("--keyword", type=str, default="DevOps Engineer", help="Job keyword")
    parser.add_argument("--location", type=str, default="Remote", help="Job location")
    parser.add_argument("--pages", type=int, default=3, help="Pages to scan")
    parser.add_argument("--days", type=int, default=7, help="Filter by posting age (1=past 24h, 7=past week, 30=past month)")
    
    args = parser.parse_args()
    search_recent_jobs(args.keyword, args.location, args.pages, args.days)
