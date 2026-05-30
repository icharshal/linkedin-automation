# LinkedIn Automation Agent Configuration

This document provides instructions for Antigravity or any sub-agents operating within this repository to maintain, run, and update the LinkedIn automation suite.

---

## 🛠️ Main Scripts & Components

- [linkedin_config.py](file:///d:/mygithub/linkedin-automation/linkedin_config.py): Base configurations, session profiles, default timeouts, and stealth browser arguments.
- [browser_utils.py](file:///d:/mygithub/linkedin-automation/browser_utils.py): Shared Playwright context builder and screenshot helpers.
- [auth.py](file:///d:/mygithub/linkedin-automation/auth.py): Verifies login state and hosts the manual session creator.
- [list_connections.py](file:///d:/mygithub/linkedin-automation/list_connections.py): Scrapes your connections manager and saves results to `linkedin_connections.csv`.
- [send_message.py](file:///d:/mygithub/linkedin-automation/send_message.py): Sends a direct message to a 1st-degree connection by profile URL and message text.
- [auto_apply.py](file:///d:/mygithub/linkedin-automation/auto_apply.py): Automates the LinkedIn Easy Apply modal for a given job URL.
- [check_recent_jobs.py](file:///d:/mygithub/linkedin-automation/check_recent_jobs.py): Searches for recent postings and saves structured CSV results.
- [capture_api.py](file:///d:/mygithub/linkedin-automation/capture_api.py): Intercepts background Voyager API, job search endpoints, and JSON responses.
- [review_profile.py](file:///d:/mygithub/linkedin-automation/review_profile.py): Automates profile summary/headline scanning and report generation.
- [verify_certifications_posts.py](file:///d:/mygithub/linkedin-automation/verify_certifications_posts.py): Scrapes certifications and recent activity and appends to profile report.
- [download_feed_content.py](file:///d:/mygithub/linkedin-automation/download_feed_content.py): Intercepts video/document request streams and downloads files.
- [check_network.py](file:///d:/mygithub/linkedin-automation/check_network.py): Scrapes pending connection requests/invitations.
- [check_messages.py](file:///d:/mygithub/linkedin-automation/check_messages.py): Retrieves messaging inbox details and unread flags.
- [check_notifications.py](file:///d:/mygithub/linkedin-automation/check_notifications.py): Scrapes latest general notifications.

---

## ⚙️ Commands

### Authenticate / Renew Session
```bash
python auth.py
```

### Capture Background APIs
```bash
python capture_api.py
```

### Search Recent Jobs
```bash
python check_recent_jobs.py --keyword "Python Developer" --location "Remote" --pages 3 --days 7
```

### Review Profile & Verify Content
```bash
python review_profile.py
python verify_certifications_posts.py
```

### Scan & Download Media
```bash
python download_feed_content.py
```

### Check Inbox & Network Status
```bash
python check_network.py
python check_messages.py
python check_notifications.py
```



---

## 🔒 Safety and Anti-Bot Precautions
- **Stealth Overrides**: Standard headless options may trigger Captcha filters. Always check browser logs or screenshot outcomes using `browser_utils.take_screenshot()` if pages fail to render.
- **Run Headed**: LinkedIn aggressively checks for headless indicators. It is highly recommended to run scripts headed (i.e. `HEADLESS = False` in config).
