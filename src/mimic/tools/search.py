"""Web Search Tool

Uses Tavily for web searches.
"""

import os
from typing import Optional

from langchain_core.tools import tool
from tavily import TavilyClient


@tool
def web_search(query: str, max_results: int = 3) -> str:
    """Search the web for package versions, docs, or security CVEs.
    
    Args:
        query: The search query (e.g., "python-dotenv latest version",
               "psycopg2 vs asyncpg comparison", "CVE fastapi 2024")
        max_results: Maximum number of results to return (default: 3)
    
    Returns:
        Formatted search results with URLs and content snippets
    """
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "❌ Error: TAVILY_API_KEY missing."
    
    try:
        client = TavilyClient(api_key=api_key)
        response = client.search(
            query,
            search_depth="advanced",
            max_results=max_results
        )
        
        results = []
        for r in response.get('results', []):
            content = r.get('content', '')[:500]
            results.append(f"**URL:** {r['url']}\n**Content:** {content}...")
        
        if not results:
            return f"No results found for: {query}"
        
        return "\n\n---\n\n".join(results)
        
    except Exception as e:
        return f"❌ Search failed: {e}"
