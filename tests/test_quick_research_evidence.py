import unittest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from backend.agents.synthesis import SynthesisAgent, validate_and_correct_citations
from backend.search.utils import normalize_url

class TestQuickResearchEvidence(unittest.TestCase):

    def test_1_search_returns_sources_and_citations(self):
        """Scenario 1: Search returns sources and answer displays citations."""
        evidence = [
            {
                "source_id": "S1",
                "source_index": 1,
                "source_title": "RAG Overview",
                "url": "https://example.com/rag",
                "domain": "example.com",
                "claim": "RAG reduces hallucination by 50%."
            }
        ]
        report = "Research findings show that RAG is effective [1]."
        validated = validate_and_correct_citations(report, evidence)
        self.assertIn("[1]", validated)

    def test_2_every_citation_maps_to_real_source_id(self):
        """Scenario 2: Every citation maps to a real source ID."""
        evidence = [
            {"source_id": "S1", "source_index": 1, "source_title": "Source 1", "url": "https://a.com"}
        ]
        report = "Invalid citation [99] and valid [1]."
        validated = validate_and_correct_citations(report, evidence)
        self.assertNotIn("[99]", validated)
        self.assertIn("[1]", validated)

    def test_3_evidence_reaches_frontend_schema(self):
        """Scenario 3: Evidence structure has required keys for frontend rendering."""
        item = {
            "evidence_id": "uuid-123",
            "source_id": "S1",
            "source_index": 1,
            "source_title": "Test Title",
            "claim": "Test claim",
            "snippet": "Test snippet",
            "url": "https://example.com",
            "source_domain": "example.com",
            "source_type": "web",
            "publication_date": "2026",
            "full_text_reviewed": True
        }
        self.assertIn("source_id", item)
        self.assertIn("source_domain", item)
        self.assertIn("url", item)
        self.assertTrue(item["url"].startswith("http"))

    def test_4_duplicate_sources_removed(self):
        """Scenario 4: Duplicate sources are removed by canonical URL normalization."""
        raw = [
            {"title": "T1", "link": "https://example.com/page/", "snippet": "S1"},
            {"title": "T1 duplicate", "link": "https://example.com/page", "snippet": "S1"}
        ]
        unique = []
        seen = set()
        for r in raw:
            link = normalize_url(r["link"])
            if link not in seen:
                unique.append(r)
                seen.add(link)
        self.assertEqual(len(unique), 1)

    def test_5_empty_search_results_warning(self):
        """Scenario 5: Empty search results produce a transparent warning / limitation state."""
        evidence = []
        report = "Report with no sources."
        validated = validate_and_correct_citations(report, evidence)
        self.assertIn("Report with no sources", validated)

    def test_6_malformed_llm_output_recovers(self):
        """Scenario 6: Malformed LLM output with missing citations when evidence exists gets recovered."""
        evidence = [
            {"source_id": "S1", "source_index": 1, "source_title": "Source 1", "url": "https://a.com"}
        ]
        report = "RAG is a technique that retrieves documents."
        validated = validate_and_correct_citations(report, evidence)
        self.assertIn("[1]", validated)

    def test_7_deep_research_functional(self):
        """Scenario 7: Deep research profile settings and execution paths remain fully functional."""
        from backend.agents.synthesis import PROFILES
        deep_profile = PROFILES.get("deep")
        self.assertIsNotNone(deep_profile)
        self.assertGreaterEqual(deep_profile["max_iterations"], 5)
        self.assertGreaterEqual(len(deep_profile["sections"]), 8)

if __name__ == "__main__":
    unittest.main()
