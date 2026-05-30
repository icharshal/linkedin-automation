# LinkedIn Automation Suite

This project contains modular automation scripts to interface with LinkedIn using Playwright and Python.

## 🚀 Getting Started

### 1. Installation
Install the required dependencies and Playwright binaries:
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Run Configuration
Configurations like user data directories, timeouts, and user agents are located in [linkedin_config.py](file:///d:/mygithub/linkedin-automation/linkedin_config.py).

### 3. Setup Persistent Browser Session (Login)
LinkedIn requires authentication. Run the interactive session generator to log in manually:
```bash
python auth.py
```
This opens a headed browser window. Sign in with your credentials. Once the home feed loads, the session data is saved to `linkedin_profile/` and will be reused automatically in future headless runs.

---

## 🛠️ Usage Instructions

### Search Recent Jobs
Query recent jobs posted in the past 24 hours, past week, or month, and export details to `linkedin_jobs.csv`:
```bash
python check_recent_jobs.py --keyword "DevOps Engineer" --location "Remote" --pages 3 --days 7
```

**Parameters:**
- `--keyword`: Search keyword (default: `"DevOps Engineer"`)
- `--location`: Target location (default: `"Remote"`)
- `--pages`: Number of search result pages to scan (default: `3`)
- `--days`: Filter postings by age (`1` = past 24 hours, `7` = past week, `30` = past month)

### Capture Background APIs
Intercept background API calls (e.g., GraphQL, Voyager, endpoints, and search triggers) while you browse or when automations trigger:
```bash
python capture_api.py
```
This opens the browser and outputs active URL requests, methods, payloads, and JSON responses to your terminal console in real-time.

### Review Profile & Suggestions
Run the automated layout auditor and profile metadata scraper:
```bash
python review_profile.py
```
This generates a markdown report detailing recommendations for your profile headline, banner, and summary.

### Verify Certifications & Posts
Audit active licenses/certifications and scrape recent posts:
```bash
python verify_certifications_posts.py
```
It takes visual screenshots and appends a verified listing to your profile report.

### Download Learning Content
Automatically scan your feed for downloadable PDF slides or video presentations, and save them:
```bash
python download_feed_content.py
```

### Check Inbox, Network & Alerts
Quickly monitor incoming connection invites, unread messaging threads, and active alerts:
```bash
# Check pending connection invites
python check_network.py

# Check messaging inbox and unread threads
python check_messages.py

# Check general activity alerts and notifications
python check_notifications.py
```


