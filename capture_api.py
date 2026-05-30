"""
capture_api.py - Monitor and log background API calls on LinkedIn.
This script launches Chromium, listens to all network requests/responses,
and filters for API calls, displaying their endpoints, methods, and payloads.
"""

import sys
import io
import time
import json
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding to avoid console print crashes
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def on_response(response):
    url = response.url
    # Filter for typical LinkedIn API gateways or fetch calls
    if "linkedin.com" in url and any(kw in url.lower() for kw in ["/api/", "voyager", "graphql", "identity", "jobs"]):
        try:
            method = response.request.method
            status = response.status
            payload = response.request.post_data
            
            print(f"\n[API Call Detected]")
            print(f"URL:    {url}")
            print(f"Method: {method}")
            print(f"Status: {status}")
            
            if payload:
                print(f"Request Payload: {payload}")
                
            # Attempt to read response JSON if successful
            if 200 <= status < 300:
                try:
                    data = response.json()
                    # Pretty print the first 800 characters of the JSON response
                    print(f"Response JSON: {json.dumps(data, indent=2)[:800]} (truncated)")
                except Exception:
                    pass
            print("-" * 60)
        except Exception:
            pass

def main():
    print("Starting browser and monitoring network traffic for LinkedIn API calls...")
    print("Perform actions (like clicking jobs, viewing messages, or editing profile) in the browser window to capture them.")
    print("Press Ctrl+C in this terminal to stop monitoring.\n")

    with sync_playwright() as p:
        # Launch headed context so user can interact
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        
        # Register response listener
        page.on("response", on_response)
        
        try:
            # Go to home or feed page
            page.goto("https://www.linkedin.com/")
            
            # Keep browser open to allow manual interaction
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopped monitoring.")
        except Exception as e:
            print(f"Error occurred: {e}")
        finally:
            context.close()

if __name__ == "__main__":
    main()
