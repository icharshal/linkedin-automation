FROM mcr.microsoft.com/playwright/python:v1.44.0-jammy

# Set the working directory in the container
WORKDIR /app

# Copy dependency files first to leverage caching
COPY requirements.txt /app/

# Install python dependencies (including playwright and fastmcp)
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir mcp[cli]

# Copy the rest of the application files
COPY . /app

# Install Playwright browsers (especially chromium) and their dependencies
RUN playwright install chromium

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# Run the MCP server using stdio transport
CMD ["python", "mcp/server.py"]
