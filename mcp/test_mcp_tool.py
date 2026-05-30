import asyncio
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Ensure current directory is in path to load server
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from server import linkedin_search_recent_jobs, SearchJobsInput

async def test():
    print("⚡ [MCP Simulation] Calling tool: linkedin_search_recent_jobs")
    print("Parameters: keyword='Python Developer', location='Remote', pages=1, days=7\n")
    
    params = SearchJobsInput(
        keyword="Python Developer",
        location="Remote",
        pages=1,
        days=7
    )
    
    # Execute the async tool
    result = await linkedin_search_recent_jobs(params)
    
    print("\n--- MCP Tool Output ---")
    print(result[:2000]) # Print first 2000 chars of result
    print("...\n[Output truncated for readability]")

if __name__ == "__main__":
    asyncio.run(test())
