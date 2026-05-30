import argparse
import io
import sys
import time
from playwright.sync_api import sync_playwright
import browser_utils
import linkedin_config as config

# Force UTF-8 stdout encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def safe_screenshot(page, name: str):
    """Take screenshot but never crash the main flow."""
    try:
        browser_utils.take_screenshot(page, name)
    except Exception as e:
        print(f"[WARN] Screenshot failed (non-fatal): {e}")


def send_message_to_connection(profile_url: str, message: str):
    """
    Navigate to a LinkedIn connection's profile and send them a direct message
    using the 'Message' button on their profile page.
    """
    print(f"\n--- Sending LinkedIn Message ---")
    print(f"Target Profile : {profile_url}")
    print(f"Message        : {message}\n")

    with sync_playwright() as p:
        context = browser_utils.get_browser_context(p, headless=False)
        page = context.pages[0] if context.pages else context.new_page()

        # ── 1. Verify session ────────────────────────────────────────────────
        print("Checking session validity...")
        try:
            page.goto("https://www.linkedin.com/", wait_until="domcontentloaded", timeout=20000)
            time.sleep(3)
        except Exception:
            pass

        if not page.locator(".global-nav, #global-nav-search, div.feed-identity-module").first.is_visible(timeout=5000):
            print("[ERROR] Session expired. Please run 'python auth.py' to log in.")
            context.close()
            return "[ERROR] Session expired."

        # ── 2. Navigate to target profile ───────────────────────────────────
        print(f"Navigating to profile: {profile_url}")
        try:
            page.goto(profile_url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            print("[INFO] Navigation timeout - continuing anyway...")

        # Wait for the profile action buttons to appear
        try:
            page.locator(".pvs-profile-actions, .pv-top-card--list-bullet").wait_for(timeout=10000)
        except Exception:
            pass
        time.sleep(3)

        safe_screenshot(page, "send_message_profile")

        # ── 3. Click the "Message" button ───────────────────────────────────
        # Strategy A: JS click — finds button by visible inner text
        clicked = False
        try:
            result = page.evaluate("""
                () => {
                    const btns = [...document.querySelectorAll('button')];
                    const msgBtn = btns.find(b => b.innerText.trim().toLowerCase() === 'message');
                    if (msgBtn) {
                        msgBtn.click();
                        return true;
                    }
                    return false;
                }
            """)
            if result:
                clicked = True
                print("[OK] Clicked Message button via JS innerText search.")
        except Exception as e:
            print(f"[WARN] JS click failed: {e}")

        # Strategy B: Playwright text locator
        if not clicked:
            try:
                page.get_by_role("button", name="Message").first.click(timeout=5000)
                clicked = True
                print("[OK] Clicked Message button via role locator.")
            except Exception:
                pass

        # Strategy C: CSS selector with text
        if not clicked:
            try:
                btn = page.locator("button:has-text('Message')").first
                btn.click(timeout=5000)
                clicked = True
                print("[OK] Clicked Message button via CSS text selector.")
            except Exception:
                pass

        if not clicked:
            safe_screenshot(page, "send_message_no_button")
            msg = "[ERROR] Could not find the Message button."
            print(msg)
            context.close()
            return msg

        # Wait for messaging modal / panel to open
        time.sleep(4)
        safe_screenshot(page, "send_message_modal_open")

        # ── 4. Type the message ──────────────────────────────────────────────
        compose_selectors = [
            ".msg-form__contenteditable[contenteditable='true']",
            "[contenteditable='true']",
            ".msg-form__contenteditable",
        ]

        typed = False
        for sel in compose_selectors:
            try:
                box = page.locator(sel).first
                if box.is_visible(timeout=4000):
                    box.click()
                    time.sleep(0.5)
                    # Clear any placeholder and type
                    box.type(message, delay=50)
                    typed = True
                    print(f"[OK] Typed message into compose box: {sel}")
                    break
            except Exception:
                continue

        if not typed:
            # Fallback: JS focus + type
            try:
                page.evaluate("""
                    () => {
                        const box = document.querySelector('.msg-form__contenteditable[contenteditable="true"]')
                                 || document.querySelector('[contenteditable="true"]');
                        if (box) { box.focus(); return true; }
                        return false;
                    }
                """)
                page.keyboard.type(message, delay=50)
                typed = True
                print("[OK] Typed message via keyboard after JS focus.")
            except Exception as e:
                print(f"[WARN] JS type fallback failed: {e}")

        if not typed:
            safe_screenshot(page, "send_message_no_compose_box")
            msg = "[ERROR] Could not find the compose box."
            print(msg)
            context.close()
            return msg

        time.sleep(1)
        safe_screenshot(page, "send_message_typed")

        # ── 5. Send the message ──────────────────────────────────────────────
        send_selectors = [
            "button.msg-form__send-button",
            "button[type='submit']",
            "[aria-label='Send']",
        ]

        sent = False
        for sel in send_selectors:
            try:
                btn = page.locator(sel).first
                if btn.is_enabled(timeout=3000):
                    btn.click()
                    sent = True
                    print(f"[OK] Clicked Send via: {sel}")
                    break
            except Exception:
                continue

        # Keyboard fallback
        if not sent:
            try:
                page.keyboard.press("Control+Return")
                sent = True
                print("[OK] Sent via Ctrl+Enter keyboard shortcut.")
            except Exception:
                pass

        time.sleep(2)
        safe_screenshot(page, "send_message_sent")

        result = (
            f"[SUCCESS] Message sent to {profile_url}."
            if sent
            else "[ERROR] Could not click Send. Message was NOT sent."
        )
        print(result)
        context.close()
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send a LinkedIn message to a connection.")
    parser.add_argument("--profile-url", required=True, help="Full LinkedIn profile URL of the recipient.")
    parser.add_argument("--message", required=True, help="The message text to send.")
    args = parser.parse_args()

    send_message_to_connection(args.profile_url, args.message)
