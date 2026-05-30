import os
import sys
import io
import time
import requests
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding to avoid console print crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def parse_and_download():
    # Setup downloads directory
    downloads_dir = os.path.join(config.BASE_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    
    print("\n--- Scanning LinkedIn Feed for Educational Content ---")
    print(f"Downloads target folder: {downloads_dir}")
    
    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        
        # Verify Session
        print("Checking session validity...")
        page.goto("https://www.linkedin.com/")
        time.sleep(3)
        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] Session expired. Please run 'python auth.py' to log in.")
            context.close()
            return
            
        # Dictionary to store detected video URLs
        video_urls = {}
        
        # Listen to all network responses to capture raw mp4 streams
        def response_handler(response):
            try:
                url = response.url
                content_type = response.headers.get("content-type", "")
                if ".mp4" in url.lower() or "video/" in content_type:
                    # Truncate clean URL
                    clean_url = url.split("?")[0]
                    if clean_url not in video_urls:
                        video_urls[clean_url] = url
                        print(f"Captured live video stream URL: {clean_url}")
            except Exception:
                pass
                
        page.on("response", response_handler)
        
        print("Authenticated. Scanning feed (scrolling to trigger video playback)...")
        
        # Scroll down and wait to trigger lazy loads and video request events
        for scroll_step in range(6):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(3)
            
        print(f"\nScan completed. Intercepted {len(video_urls)} live video streams.")
        
        content_count = 0
        # Download intercepted videos
        for idx, (clean_url, full_url) in enumerate(video_urls.items()):
            content_count += 1
            video_filename = f"feed_video_{int(time.time())}_{content_count}.mp4"
            video_path = os.path.join(downloads_dir, video_filename)
            print(f"Downloading Video #{content_count} from: {clean_url}...")
            try:
                # Bypass headers to mimic browser request
                headers = {
                    "User-Agent": config.USER_AGENT,
                    "Referer": "https://www.linkedin.com/"
                }
                res = requests.get(full_url, headers=headers, stream=True, timeout=20)
                if res.status_code == 200:
                    with open(video_path, 'wb') as f:
                        for chunk in res.iter_content(chunk_size=1024*1024):
                            if chunk:
                                f.write(chunk)
                    print(f"✓ Video #{content_count} downloaded successfully.")
                else:
                    print(f"✗ Failed. Status: {res.status_code}")
            except Exception as e:
                print(f"✗ Download failed: {e}")
                
        context.close()

if __name__ == "__main__":
    parse_and_download()
