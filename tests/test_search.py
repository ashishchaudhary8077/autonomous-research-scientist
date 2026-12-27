import unittest
import os
import asyncio
from unittest.mock import MagicMock, patch
from backend.search.serpapi_provider import SerpApiProvider
from backend.search.cached_provider import CachedSearchProvider

class TestSearchProviders(unittest.TestCase):

    @patch("backend.search.serpapi_provider.requests.get")
    def test_serpapi_provider_success(self, mock_get):
        # Mocking the env var
        with patch.dict(os.environ, {"SERPAPI_API_KEY": "test_key"}):
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "organic_results": [
                    {"title": "Title 1", "link": "https://example.com/", "snippet": "Snippet 1"},
                    {"title": "Title 2", "link": "https://example.com/other/", "snippet": "Snippet 2"}
                ]
            }
            mock_get.return_value = mock_response

            provider = SerpApiProvider()
            results = asyncio.run(provider.search("test query"))

            self.assertEqual(len(results), 2)
            # Check normalization (trailing slash)
            self.assertEqual(results[0]["link"], "https://example.com")

    def test_cached_provider(self):
        mock_provider = MagicMock()
        # Returning a duplicate
        mock_provider.search.return_value = [
            {"title": "T1", "link": "https://a.com", "snippet": "S1"},
            {"title": "T1", "link": "https://a.com", "snippet": "S1"}
        ]

        cached_provider = CachedSearchProvider(mock_provider)

        # First call hits mock_provider
        results1 = cached_provider.search("test query")
        self.assertEqual(len(results1), 1) # Deduplicated
        self.assertEqual(mock_provider.search.call_count, 1)

        # Second call hits cache
        results2 = cached_provider.search("test query")
        self.assertEqual(len(results2), 1)
        self.assertEqual(mock_provider.search.call_count, 1) # Still 1

if __name__ == "__main__":
    unittest.main()
