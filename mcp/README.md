# LinkedIn MCP Server Configuration & Run Guide

This directory contains the configurations and files to run the LinkedIn automation suite as a **Model Context Protocol (MCP)** server.

---

## 📦 Docker Container Execution

To run the automation in a isolated, zero-dependency environment, we pack the suite inside a Docker container configured with a virtual display buffer (`Xvfb`) and Chromium.

### 1. Build the Docker Image
Run the build from the project root directory:
```bash
docker build -t linkedin-mcp -f mcp/Dockerfile .
```

### 2. Run the Container
Mount your local authenticated `linkedin_profile` directory to ensure Playwright preserves your active session:
```bash
docker run -it --rm --name linkedin-mcp-instance -v ${PWD}/linkedin_profile:/app/linkedin_profile linkedin-mcp
```

*Note: Ensure no local Chrome or Playwright instances are currently accessing the `linkedin_profile` directory on the host to prevent locking conflicts.*

---

## 🔌 Connecting to Claude Desktop / IDEs

Add the following config block to your Claude Desktop configuration file (located at `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "linkedin-mcp": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-v",
        "D:/mygithub/linkedin-automation/linkedin_profile:/app/linkedin_profile",
        "linkedin-mcp"
      ]
    }
  }
}
```

*(Verify the absolute path to your `linkedin_profile` folder matches your host file system path).*

---

## 🛠️ Exposed MCP Tools

1. **`linkedin_search_recent_jobs`**: Scrape recent job listings matching custom titles and locations.
2. **`linkedin_review_profile`**: Extract summary/headline and write recommendations.
3. **`linkedin_verify_certs_posts`**: Extract and verify active certifications and posts.
4. **`linkedin_check_network`**: List pending incoming connection requests.
5. **`linkedin_check_messages`**: Scan active conversations and check for unread threads.
6. **`linkedin_check_notifications`**: List recent activity notifications.
7. **`linkedin_download_feed_content`**: Automatically scan the feed for downloadable PDF/video resources.
