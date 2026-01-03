from typing import List, Dict, Any, Optional
import os
from pydantic import BaseModel

# --- Domain Models ---

class SearchResult(BaseModel):
    matched_items: List[str]
    metadata: Dict[str, Any]
    suggested_intent: str = "read_only"

# --- Components ---

class SearchRouter:
    """
    Segment S1: Search Router
    """
    @staticmethod
    def is_search_intent(payload: Dict[str, Any]) -> bool:
        return payload.get("intent") == "search"

class IndexQuery:
    """
    Segment S2: Index Query
    Read-only local file search.
    """
    @staticmethod
    def search_filesystem(query: str, root_path: str = ".") -> List[str]:
        # Safety: Ensure we don't go outside intent
        # Simple glob/walking for "filenames" matching query
        results = []
        try:
            # Simple simulation of "Search"
            # In a real engine, we'd query an inverted index.
            # Here we just scan filenames in current dir (recursive).
            for root, _, files in os.walk(root_path):
                for file in files:
                    if query.lower() in file.lower():
                        results.append(os.path.join(root, file))
                    if len(results) > 50: break # Limit
                if len(results) > 50: break
        except Exception:
            return []
        return results

class ResultFormatter:
    """
    Segment S3: Result Formatter
    """
    @staticmethod
    def format_results(items: List[str], query: str) -> Dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            # We don't have ID here easily unless passed, usually upper layer attaches it.
            # We return the result dict payload
            "result": {
                "type": "search_results",
                "query": query,
                "count": len(items),
                "items": items,
                "metadata": {
                    "mode": "read_only",
                    "safe": True
                }
            }
        }
