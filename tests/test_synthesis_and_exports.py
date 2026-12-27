import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.agents.synthesis import SynthesisAgent
from backend.api.routes import SessionLocal
from backend.models.session import ResearchSession
import uuid

class TestSynthesisAndExports(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    @patch("backend.agents.synthesis.LLMClient")
    def test_synthesis_agent_multi_section(self, mock_llm_client_cls):
        mock_llm = AsyncMock()
        mock_llm.generate_text.return_value = "This is synthesized content [1]."

        agent = SynthesisAgent(mock_llm)
        evidence = [
            {"source_title": "Source 1", "url": "https://example.com/1", "claim": "Claim 1"},
            {"source_title": "Source 2", "url": "https://example.com/2", "claim": "Claim 2"}
        ]

        import asyncio
        result = asyncio.run(agent.execute({"evidence": evidence, "question": "Test Question"}))

        self.assertIn("report", result)
        report = result["report"]
        self.assertIn("Executive Summary", report)
        self.assertIn("References", report)
        self.assertIn("[1] Source 1", report)

    def test_download_endpoints_error_handling(self):
        # Nonexistent session
        fake_id = str(uuid.uuid4())
        response = self.client.get(f"/api/v1/research/{fake_id}/report.md")
        self.assertEqual(response.status_code, 404)

        response = self.client.get(f"/api/v1/research/{fake_id}/report.pdf")
        self.assertEqual(response.status_code, 404)

    @patch("backend.api.routes.SessionLocal")
    def test_download_report_ready(self, mock_session_local):
        # Mock session with report
        mock_session = ResearchSession(
            id="test-session-1",
            question="What is quantum computing?",
            state="COMPLETED",
            final_report="# Research Report\n\n## Executive Summary\nQuantum computing uses qubits [1].\n\n## References\n- [1] IBM Quantum. Available at: https://ibm.com"
        )

        mock_db = mock_session_local.return_value.__enter__.return_value
        mock_db.query.return_value.filter.return_value.first.return_value = mock_session

        response = self.client.get("/api/v1/research/test-session-1/report.md")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Quantum computing", response.text)

        response = self.client.get("/api/v1/research/test-session-1/report.pdf")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "application/pdf")

if __name__ == "__main__":
    unittest.main()
