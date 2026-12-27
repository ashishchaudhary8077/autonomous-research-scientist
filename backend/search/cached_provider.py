import hashlib
import json
from typing import List, Dict, Any
from .provider import SearchProvider

# Simple in-memory cache
cache: Dict[str, List[Dict[str, Any]]] = {}

class CachedSearchProvider(SearchProvider):
    def __init__(self, provider: SearchProvider):
        self.provider = provider

    def _generate_key(self, query: str) -> str:
        """
        Generate a deterministic key for the query.
        """
        # Use lowercase and strip whitespace for a deterministic key
        return hashlib.sha256(query.lower().strip().encode('utf-8')).hexdigest()

    def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute search query with caching and deduplication.
        """
        key = self._generate_key(query)

        if key in cache:
            return cache[key]

        results = self.provider.search(query)

        # Deduplication logic based on URL
        unique_results = []
        seen_links = set()

        for result in results:
            link = result.get("link")
            if link and link not in seen_links:
                unique_results.append(result)
                seen_links.add(link)

        cache[key] = unique_results
        return unique_results
