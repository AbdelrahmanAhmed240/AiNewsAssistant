from .news_search import search_recent_news

def news_by_location(location: str, top_k: int = 3):
    """
    Search for recent news about events and developments in a specific
    country, city, or region (e.g., Egypt, France, Alexandria, United States).

    top_k defaults to 3 (max 5).
    """
    if not location or not location.strip():
        return "Please provide a valid location."

    query = f"Latest news about events and developments in {location.strip()}"
    return search_recent_news(query, top_k=top_k)