from .news_search import search_recent_news

def live_news_search(query: str, top_k: int = 3):
    """
    Search for current news using a natural-language query or question.

    Use this tool for general headlines, breaking news, world events,
    or specific questions. top_k defaults to 3 (max 5).
    """
    if not query or not query.strip():
        return "Please provide a valid news query."

    return search_recent_news(query.strip(), top_k=top_k)