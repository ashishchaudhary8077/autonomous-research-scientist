import asyncio
import os
import requests
import time
import urllib.parse
from typing import List, Dict, Any
from .provider import SearchProvider
from .utils import normalize_url

class SerpApiProvider(SearchProvider):
    def __init__(self, retries: int = 3, backoff_factor: float = 0.5):
        self.api_key = os.getenv("SERPAPI_API_KEY")
        if not self.api_key:
            raise ValueError("SERPAPI_API_KEY environment variable not set")
        self.retries = retries
        self.backoff_factor = backoff_factor
        self.base_url = "https://serpapi.com/search"

    async def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute a search query using SerpApi and return normalized results.
        """
        print(f"[SEARCH] query={query} request started")
        params = {
            "q": query,
            "api_key": self.api_key,
            "engine": "google"
        }

        last_exception = None
        for i in range(self.retries):
            try:
                print(f"[SEARCH] Sending HTTP GET request to {self.base_url} with params {params}")
                response = requests.get(self.base_url, params=params, timeout=120.0)
                print(f"[SEARCH] Response received. Status: {response.status_code}")
                response.raise_for_status()
                data = response.json()

                results = data.get("organic_results", [])
                print(f"[SEARCH] DEBUG: data keys found: {data.keys()}")
                print(f"[SEARCH] query={query} response received status=200 results={len(results)}")

                # Normalize results
                normalized_results = []
                for result in results:
                    link = normalize_url(result.get("link", ""))
                    parsed = urllib.parse.urlparse(link)
                    domain = parsed.netloc or "web"
                    normalized_results.append({
                        "title": result.get("title", "Untitled"),
                        "link": link,
                        "snippet": result.get("snippet", ""),
                        "domain": domain,
                        "source_type": "web/news",
                        "source": "serpapi"
                    })
                return normalized_results

            except Exception as e:
                import traceback
                print(f"[SEARCH] query={query} attempt {i+1} failed: {str(e)}")
                print(f"[SEARCH] Sleeping for {self.backoff_factor * (4 ** i)} seconds before retry.")
                await asyncio.sleep(self.backoff_factor * (4 ** i))
                traceback.print_exc()
                last_exception = e

        print(f"[SEARCH] query={query} failed after {self.retries} attempts: {str(last_exception)}")
        return []
