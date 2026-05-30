"""
LinkedIn MCP Server
Exposes LinkedIn automation actions as Model Context Protocol tools.
"""

import sys
import os
import subprocess
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("linkedin_mcp")

# Get path of parent directory to locate scripts
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_script(script_name: str, args: List[str] = []) -> str:
    """Helper to run a workspace script as a subprocess and capture output."""
    script_path = os.path.join(BASE_DIR, script_name)
    if not os.path.exists(script_path):
        return f"Error: Script not found at {script_path}"
        
    cmd = [sys.executable, script_path] + args
    try:
        # Terminate any running chrome instances to prevent profile lock issues
        if sys.platform == "win32":
            subprocess.run("taskkill /f /im chrome.exe", shell=True, capture_output=True)
        else:
            subprocess.run("pkill -f chrome", shell=True, capture_output=True)
            subprocess.run("pkill -f chromium", shell=True, capture_output=True)
        
        result = subprocess.run(
            cmd,
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180
        )
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Execution Failed (Code {result.returncode}):\nStdout:\n{result.stdout}\nStderr:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: Execution timed out after 3 minutes."
    except Exception as e:
        return f"Error running script: {str(e)}"

# --- Input Models ---

class SearchJobsInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    keyword: str = Field(default="DevOps Engineer", description="Job title or search keyword")
    location: str = Field(default="Remote", description="Job location (e.g., Remote, India)")
    pages: int = Field(default=3, description="Number of search result pages to scan", ge=1, le=10)
    days: int = Field(default=7, description="Filter postings by age (1=past 24h, 7=past week, 30=past month)", ge=1, le=30)

class AutoApplyInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    url: str = Field(..., description="The LinkedIn Job View URL (e.g., https://www.linkedin.com/jobs/view/123456/)")

class SendMessageInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    profile_url: str = Field(..., description="Full LinkedIn profile URL of the recipient (e.g., https://www.linkedin.com/in/username)")
    message: str = Field(..., description="The message text to send to the connection")

# --- Tools ---

@mcp.tool(
    name="linkedin_search_recent_jobs",
    annotations={
        "title": "Search Recent Jobs",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def linkedin_search_recent_jobs(params: SearchJobsInput) -> str:
    """Search LinkedIn for recent job postings matching criteria.

    Args:
        params: Container for search filters (keyword, location, pages, days).
    """
    args = [
        "--keyword", params.keyword,
        "--location", params.location,
        "--pages", str(params.pages),
        "--days", str(params.days)
    ]
    return run_script("check_recent_jobs.py", args)

@mcp.tool(
    name="linkedin_review_profile",
    annotations={
        "title": "Review Profile",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def linkedin_review_profile() -> str:
    """Scrapes your LinkedIn profile summary and headline, and generates layout analysis report."""
    return run_script("review_profile.py")

@mcp.tool(
    name="linkedin_verify_certs_posts",
    annotations={
        "title": "Verify Certifications & Activity",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def linkedin_verify_certs_posts() -> str:
    """Scrapes profile licenses, certifications, and recent posts to verify profile details."""
    return run_script("verify_certifications_posts.py")

@mcp.tool(
    name="linkedin_check_network",
    annotations={
        "title": "Check Network Invitations",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def linkedin_check_network() -> str:
    """Retrieve list of incoming connection requests and pending invitations."""
    return run_script("check_network.py")

@mcp.tool(
    name="linkedin_check_messages",
    annotations={
        "title": "Check Messages",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def linkedin_check_messages() -> str:
    """Check messaging inbox threads, list latest conversations, and print unread counts."""
    return run_script("check_messages.py")

@mcp.tool(
    name="linkedin_check_notifications",
    annotations={
        "title": "Check Notifications",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def linkedin_check_notifications() -> str:
    """Scrapes and prints your latest general activity notifications and alerts."""
    return run_script("check_notifications.py")

@mcp.tool(
    name="linkedin_download_feed_content",
    annotations={
        "title": "Download Feed Media",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def linkedin_download_feed_content() -> str:
    """Monitors home feed traffic, captures video streams and documents, and downloads them locally."""
    return run_script("download_feed_content.py")

@mcp.tool(
    name="linkedin_auto_apply",
    annotations={
        "title": "Auto Apply Job",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def linkedin_auto_apply(params: AutoApplyInput) -> str:
    """Automate the Easy Apply modal to submit a job application on LinkedIn.

    Args:
        params: Validated input containing the target job URL.
    """
    return run_script("auto_apply.py", ["--url", params.url])

@mcp.tool(
    name="linkedin_list_connections",
    annotations={
        "title": "List Connections",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def linkedin_list_connections() -> str:
    """Scrapes your LinkedIn connections manager list (names, headlines, and profile links)."""
    return run_script("list_connections.py")

@mcp.tool(
    name="linkedin_send_message",
    annotations={
        "title": "Send Message to Connection",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def linkedin_send_message(params: SendMessageInput) -> str:
    """Send a direct message to a LinkedIn 1st-degree connection.

    Args:
        params: profile_url - full LinkedIn profile URL of the recipient.
                message - the text message to send.
    """
    return run_script("send_message.py", ["--profile-url", params.profile_url, "--message", params.message])

if __name__ == "__main__":
    mcp.run()
