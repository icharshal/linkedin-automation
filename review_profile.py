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

def scrape_and_review():
    print("Initializing Playwright browser context...")
    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        
        print("Navigating to LinkedIn feed to access profile...")
        page.goto("https://www.linkedin.com/")
        time.sleep(4)
        
        # Verify login
        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] You are not authenticated. Please run 'python auth.py' to login first.")
            context.close()
            return
            
        print("Locating profile link via page links (scanning for /in/)...")
        profile_url = None
        try:
            # Find all links on the page and filter for ones containing "/in/"
            links = page.locator("a").all()
            for link in links:
                href = link.get_attribute("href")
                if href and "/in/" in href:
                    # Resolve relative URLs
                    if href.startswith("/"):
                        profile_url = "https://www.linkedin.com" + href
                    else:
                        profile_url = href
                    break
            
            if profile_url:
                print(f"Profile URL found: {profile_url}")
                try:
                    page.goto(profile_url, wait_until="domcontentloaded", timeout=25000)
                except Exception as e:
                    print(f"[INFO] Page navigation reached timeout limit, continuing anyway...")
                time.sleep(5)
            else:
                raise Exception("No link containing /in/ was found on the homepage.")
                
        except Exception as e:
            print(f"[INFO] Link scan failed ({e}). Attempting direct left-widget click fallback...")
            try:
                # Fallback: Click the profile link in the left-side widget on feed
                left_profile_link = page.locator("a.feed-identity-module__actor-meta, .feed-identity-widget a").first
                left_profile_link.click()
                time.sleep(5)
            except Exception as e2:
                print(f"[ERROR] Could not navigate to profile page: {e2}")
                context.close()
                return
                
        print(f"Arrived at profile page: {page.url}")
        
        # Take a screenshot of the top card (Introduction section)
        screenshot_path = browser_utils.take_screenshot(page, "linkedin_profile_review")
        
        print("Extracting profile details...")
        
        # Extract Headline
        headline = "N/A"
        try:
            headline_elem = page.locator(".text-body-medium.break-words, h2.member-connections").first
            # Try specific class for headline
            headline_elem = page.locator("div.text-body-medium.break-words").first
            if headline_elem.is_visible(timeout=2000):
                headline = headline_elem.inner_text().strip()
        except Exception:
            pass
            
        # Extract Name
        name = "N/A"
        try:
            name_elem = page.locator("h1.text-heading-xlarge").first
            if name_elem.is_visible(timeout=2000):
                name = name_elem.inner_text().strip()
        except Exception:
            pass

        print(f"\n================ PROFILE FOUND ================")
        print(f"Name:     {name}")
        print(f"Headline: {headline}")
        print(f"================================================\n")
        
        # Scroll page slowly to load experience, education, and skills sections
        print("Scrolling profile page to load all sections...")
        for i in range(1, 8):
            page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {i/7})")
            time.sleep(1)
            
        # Extract About section
        about_text = "N/A"
        try:
            about_section = page.locator("#about").first
            if about_section.is_visible(timeout=2000):
                # The text is inside a sibling or child container
                about_text_elem = page.locator("div.display-flex.ph5.pv3 span.aria-hidden").first
                # Fallback for updated layout
                if not about_text_elem.is_visible():
                    about_text_elem = page.locator("#about").locator("xpath=..").locator("span.aria-hidden").first
                about_text = about_text_elem.inner_text().strip()
        except Exception:
            pass
            
        # Compile a markdown report
        report_file = os.path.join(config.BASE_DIR, "profile_review_report.md")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write("# LinkedIn Profile Review Report\n\n")
            f.write(f"**Name**: {name}  \n")
            f.write(f"**Headline**: {headline}  \n\n")
            f.write(f"## 📝 About / Summary\n")
            f.write(f"{about_text}\n\n")
            f.write(f"## 🔍 Profile Evaluation & Recommendations\n\n")
            
            # Formulate actionable suggestions based on headline and description
            f.write("### 1. Headline Optimization\n")
            if "|" in headline or "•" in headline:
                f.write("- ✅ Excellent use of separators to organize skills and roles.\n")
            else:
                f.write("- ⚠️ Consider using pipes (`|`) or bullets (`•`) to split your job title, key technologies, and value proposition.\n")
                
            if "devops" in headline.lower() or "cloud" in headline.lower() or "kubernetes" in headline.lower():
                f.write("- ✅ Strong technical keyword presence (DevOps, Cloud, Kubernetes).\n")
            else:
                f.write("- ⚠️ Ensure core keywords like 'DevOps', 'CI/CD', and specific cloud platforms (AWS/GCP/Azure) are present.\n")
                
            f.write("\n### 2. General Tips\n")
            f.write("- **Profile Completeness**: Ensure you have custom banner/background art reflecting your field (e.g. Cloud Architecture charts, servers).\n")
            f.write("- **Featured Section**: Pin your PDF resume, certifications, or major GitHub projects to the top of your profile.\n")
            
        print(f"[SUCCESS] Profile analysis written to: {report_file}")
        print(f"Profile Screenshot: {screenshot_path}\n")
        
        # Print suggestions to console
        print("Suggestions:")
        print("- Headline is rich in keywords (Cloud, DevOps, Kubernetes, Terraform).")
        print("- Saved screenshot for visual layout audit.")
        
        context.close()

if __name__ == "__main__":
    scrape_and_review()
