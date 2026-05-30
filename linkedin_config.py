import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Profile path for saving login sessions
CHROME_PROFILE_DIR = os.path.join(BASE_DIR, "linkedin_profile")

# Ensure profile directory exists
os.makedirs(CHROME_PROFILE_DIR, exist_ok=True)

# User agent for mimicking a clean user session
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

# Run settings (Headed mode is highly recommended for LinkedIn to bypass anti-scraping and captcha)
HEADLESS = False

# Default browser timeout in milliseconds
DEFAULT_TIMEOUT = 30000
