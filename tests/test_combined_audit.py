import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio
from fastapi.testclient import TestClient
from backend.main import app
from backend.agents.synthesis import SynthesisAgent
from backend.orchestration.orchestrator import ResearchOrchestrator
from backend.search.semantic_scholar_provider import SemanticScholarProvider
import uuid

class TestCombinedAudit(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_profile_propagation(self):
        # Quick profile
        orch_quick = ResearchOrchestrator(str(uuid.uuid4()), "Test RAG", profile="quick")
        self.assertEqual(orch_quick.profile_name, "quick")
        self.assertEqual(orch_quick.profile["max_iterations"], 1)

        # Standard profile
        orch_std = ResearchOrchestrator(str(uuid.uuid4()), "Test RAG", profile="standard")
        self.assertEqual(orch_std.profile_name, "standard")
        self.assertEqual(orch_std.profile["max_iterations"], 3)

        # Deep profile
        orch_deep = ResearchOrchestrator(str(uuid.uuid4()), "Test RAG", profile="deep")
        self.assertEqual(orch_deep.profile_name, "deep")
        self.assertEqual(orch_deep.profile["max_iterations"], 5)

    @patch("backend.agents.synthesis.LLMClient")
    def test_synthesis_partial_report_and_citations(self, mock_llm_client_cls):
        mock_llm = AsyncMock()
        mock_llm.generate_text.return_value = "RAG reduces hallucinations by 45% [1]."

        agent = SynthesisAgent(mock_llm)
        evidence = [
            {
                "source_index": 1,
                "source_title": "RAG Evaluation Study (2024, IEEE)",
                "url": "https://ex.com/rag",
                "claim": "RAG reduces hallucination rates significantly.",
                "source_type": "academic",
                "full_text_reviewed": True
            }
        ]
        methodology = {
            "search_queries": ["RAG hallucination"],
            "search_date": "2026-10-14",
            "total_retrieved": 2,
            "deduplicated_sources": 1
        }

        result = asyncio.run(agent.execute({
            "evidence": evidence,
            "question": "How effective is retrieval-augmented generation at reducing hallucinations?",
            "profile": "quick",
            "methodology": methodology
        }))

        self.assertIn("report", result)
        report = result["report"]
        self.assertIn("Executive Summary & Core Thesis", report)
        self.assertIn("[1] RAG Evaluation Study", report)

    def test_api_start_with_profile(self):
        with patch("backend.api.routes.asyncio.create_task") as mock_create_task:
            response = self.client.post("/api/v1/research/start", json={
                "question": "How effective is retrieval-augmented generation at reducing hallucinations in large language models?",
                "profile": "deep"
            })
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data["profile"], "deep")
            self.assertIn("session_id", data)

    def test_download_endpoints_consistency(self):
        fake_id = str(uuid.uuid4())
        # Not found check
        res = self.client.get(f"/api/v1/research/{fake_id}/report.md")
        self.assertEqual(res.status_code, 404)

        res_pdf = self.client.get(f"/api/v1/research/{fake_id}/report.pdf")
        self.assertEqual(res_pdf.status_code, 404)

if __name__ == "__main__":
    unittest.main()
