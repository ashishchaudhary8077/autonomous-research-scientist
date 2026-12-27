import asyncio
import os
import sys

# Add the current directory to sys.path to allow imports
sys.path.append(os.getcwd())

from backend.orchestration.orchestrator import ResearchOrchestrator

async def run_test():
    print("Testing orchestrator loop...")
    orchestrator = ResearchOrchestrator(session_id="test_session_1", question="What is the current status of quantum computing in 2026?")
    await orchestrator.run()

if __name__ == "__main__":
    asyncio.run(run_test())
