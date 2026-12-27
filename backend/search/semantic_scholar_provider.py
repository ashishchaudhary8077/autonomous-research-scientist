import asyncio
import requests
import urllib.parse
from typing import List, Dict, Any
from .provider import SearchProvider
from .utils import normalize_url

class SemanticScholarProvider(SearchProvider):
    def __init__(self, retries: int = 3, backoff_factor: float = 0.5):
        self.retries = retries
        self.backoff_factor = backoff_factor
        self.base_url = "https://api.semanticscholar.org/graph/v1/paper/search"

    async def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute academic search using Semantic Scholar API for peer-reviewed studies and abstracts.
        """
        print(f"[SCHOLAR SEARCH] query={query} request started")
        params = {
            "query": query,
            "limit": 10,
            "fields": "title,abstract,url,venue,year,authors"
        }
        for i in range(self.retries):
            try:
                response = requests.get(self.base_url, params=params, timeout=30.0)
                response.raise_for_status()
                data = response.json()
                papers = data.get("data", [])

                normalized = []
                for paper in papers:
                    title = paper.get("title", "Untitled Paper")
                    abstract = paper.get("abstract") or "No abstract available."
                    url = paper.get("url") or f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}"
                    url = normalize_url(url)
                    parsed = urllib.parse.urlparse(url)
                    domain = parsed.netloc or "semanticscholar.org"
                    venue = paper.get("venue", "Academic Publication")
                    year = paper.get("year", "Unknown Year")

                    normalized.append({
                        "title": f"{title} ({year}, {venue})",
                        "link": url,
                        "snippet": abstract,
                        "domain": domain,
                        "source": "semantic_scholar",
                        "source_type": "academic",
                        "publication_date": str(year),
                        "full_text_reviewed": bool(paper.get("abstract")),
                        "external_id": paper.get("paperId")
                    })
                print(f"[SCHOLAR SEARCH] query={query} success papers={len(normalized)}")
                return normalized
            except Exception as e:
                print(f"[SCHOLAR SEARCH] query={query} attempt {i+1} failed: {e}")
                await asyncio.sleep(self.backoff_factor * (4 ** i))
        return []
