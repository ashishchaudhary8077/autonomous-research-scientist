import asyncio
from backend.orchestration.orchestrator import ResearchOrchestrator
from backend.orchestration.state import ResearchState
import uuid

class CriticMock:
    def __init__(self, *args, **kwargs): pass
    async def execute(self, state):
        return {"analysis": {"needs_more_research": True}}

async def test_followup():
    orchestrator = ResearchOrchestrator(str(uuid.uuid4()), "Followup test")
    # Inject mock critic
    orchestrator.critic = CriticMock()
    orchestrator.state = ResearchState.CRITICIZING
    
    # Run the orchestrator
    print("Starting follow-up test")
    await orchestrator._step()
    print(f"State after critic: {orchestrator.state}")
    assert orchestrator.state == ResearchState.FOLLOWUP
    
    # Transition to searching
    await orchestrator._step()
    print(f"State after followup: {orchestrator.state}")
    assert orchestrator.state == ResearchState.SEARCHING
    print("FOLLOW-UP TRANSITION VERIFIED")

asyncio.run(test_followup())
