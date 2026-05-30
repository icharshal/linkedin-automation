import asyncio
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Ensure current directory is in path to load server
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from server import linkedin_auto_apply, AutoApplyInput

async def test():
    print("⚡ [MCP Simulation] Calling tool: linkedin_auto_apply")
    target_url = "https://www.linkedin.com/jobs/view/4418588090/"
    print(f"Parameters: url='{target_url}'\n")
    
    params = AutoApplyInput(
        url=target_url
    )
    
    # Execute the async tool
    result = await linkedin_auto_apply(params)
    
    print("\n--- MCP Tool Output ---")
    print(result)
    print("...\n[Output truncated for readability]")

if __name__ == "__main__":
    asyncio.run(test())
