import unittest
from unittest.mock import AsyncMock, patch
import asyncio
from backend.agents.synthesis import SynthesisAgent, PROFILES
from backend.orchestration.orchestrator import ResearchOrchestrator
import uuid

class TestOptimizations(unittest.TestCase):

    @patch("backend.agents.synthesis.LLMClient")
    def test_synthesis_profiles_and_ranking(self, mock_llm_client_cls):
        mock_llm = AsyncMock()
        mock_llm.generate_text.return_value = "Optimized section content [1]."

        agent = SynthesisAgent(mock_llm)
        evidence = [
            {"source_index": 1, "source_title": "Quantum Computing 101", "url": "https://ex.com/1", "claim": "Quantum superposition is fundamental."},
            {"source_index": 2, "source_title": "Classical Computing", "url": "https://ex.com/2", "claim": "Binary bits are used in classical computing."}
        ]

        # Test quick profile
        result = asyncio.run(agent.execute({"evidence": evidence, "question": "Quantum computing", "profile": "quick"}))
        self.assertIn("report", result)
        self.assertIn("Executive Summary & Core Thesis", result["report"])

        # Test standard profile
        result_std = asyncio.run(agent.execute({"evidence": evidence, "question": "Quantum computing", "profile": "standard"}))
        self.assertIn("Empirical Evidence, Benchmarks & Quantitative Results", result_std["report"])

    def test_orchestrator_profiles(self):
        orch = ResearchOrchestrator(str(uuid.uuid4()), "Test Question", profile="quick")
        self.assertEqual(orch.profile_name, "quick")
        self.assertEqual(orch.profile["max_iterations"], 1)

        orch_deep = ResearchOrchestrator(str(uuid.uuid4()), "Test Question", profile="deep")
        self.assertEqual(orch_deep.profile_name, "deep")
        self.assertEqual(orch_deep.profile["max_iterations"], 5)

if __name__ == "__main__":
    unittest.main()
