# LinkedIn Automation Agent Configuration

This document provides instructions for Antigravity or any sub-agents operating within this repository to maintain, run, and update the LinkedIn automation suite.

---

## 🛠️ Main Scripts & Components

- [linkedin_config.py](file:///d:/mygithub/linkedin-automation/linkedin_config.py): Base configurations, session profiles, default timeouts, and stealth browser arguments.
- [browser_utils.py](file:///d:/mygithub/linkedin-automation/browser_utils.py): Shared Playwright context builder and screenshot helpers.
- [auth.py](file:///d:/mygithub/linkedin-automation/auth.py): Verifies login state and hosts the manual session creator.
- [check_recent_jobs.py](file:///d:/mygithub/linkedin-automation/check_recent_jobs.py): Searches for recent postings and saves structured CSV results.
- [capture_api.py](file:///d:/mygithub/linkedin-automation/capture_api.py): Intercepts background Voyager API, job search endpoints, and JSON responses.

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


---

## 🔒 Safety and Anti-Bot Precautions
- **Stealth Overrides**: Standard headless options may trigger Captcha filters. Always check browser logs or screenshot outcomes using `browser_utils.take_screenshot()` if pages fail to render.
- **Run Headed**: LinkedIn aggressively checks for headless indicators. It is highly recommended to run scripts headed (i.e. `HEADLESS = False` in config).
