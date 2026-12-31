"""Small in-memory search used by /blogs and /search."""
from typing import Dict, List


def matches(query: str, *fields) -> bool:
    """True when every word of the query appears somewhere in the fields."""
    text = " ".join(str(f or "") for f in fields).lower()
    return all(word in text for word in query.lower().split())


def filter_articles(articles: List[Dict], query: str = "", category: str = "") -> List[Dict]:
    return [
        a for a in articles
        if (not category or a.get("category_slug") == category)
        and matches(query, a.get("title"), a.get("summary"), a.get("category"),
                    " ".join(b.get("text", "") for b in a.get("content", [])))
    ]
