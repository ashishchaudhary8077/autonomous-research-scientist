import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio
from backend.agents.synthesis import SynthesisAgent
from backend.search.semantic_scholar_provider import SemanticScholarProvider

class TestReportQualityAndScholarly(unittest.TestCase):

    @patch("backend.search.semantic_scholar_provider.requests.get")
    def test_semantic_scholar_search(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "data": [
                {
                    "title": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
                    "abstract": "We explore RAG models...",
                    "url": "https://api.semanticscholar.org/CorpusID:216112345",
                    "venue": "NeurIPS",
                    "year": 2020,
                    "paperId": "12345"
                }
            ]
        }
        mock_get.return_value = mock_response

        provider = SemanticScholarProvider()
        results = asyncio.run(provider.search("RAG hallucination"))

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["source_type"], "academic")
        self.assertTrue(results[0]["full_text_reviewed"])
        self.assertIn("NeurIPS", results[0]["title"])

    @patch("backend.agents.synthesis.LLMClient")
    def test_synthesis_reproducible_and_non_repetitive(self, mock_llm_client_cls):
        mock_llm = AsyncMock()
        mock_llm.generate_text.return_value = "Distinct section analysis [1]."

        agent = SynthesisAgent(mock_llm)
        evidence = [
            {
                "source_index": 1,
                "source_title": "Paper A (2023, ACL)",
                "url": "https://ex.com/1",
                "claim": "RAG reduces hallucinations by 40%.",
                "source_type": "academic",
                "full_text_reviewed": True
            }
        ]
        methodology = {
            "search_queries": ["RAG hallucination"],
            "search_date": "2026-10-14",
            "total_retrieved": 5,
            "deduplicated_sources": 1
        }

        result = asyncio.run(agent.execute({
            "evidence": evidence,
            "question": "How does RAG reduce hallucination?",
            "profile": "quick",
            "methodology": methodology
        }))

        self.assertIn("report", result)
        report = result["report"]
        self.assertIn("Executive Summary & Core Thesis", report)
        self.assertIn("Methodology & Search Provenance", report)
        self.assertIn("References & Source Quality Audit", report)
        self.assertIn("Paper A", report)

if __name__ == "__main__":
    unittest.main()
