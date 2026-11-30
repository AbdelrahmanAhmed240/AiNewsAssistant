from .news_search import search_recent_news

def news_by_topics(topic: str, top_k: int = 3):
    """
    Search for recent news about a specific topic or subject
    (e.g., Artificial Intelligence, Politics, Technology, Sports, Football, Business).

    top_k defaults to 3 (max 5).
    """
    if not topic or not topic.strip():
        return "Please provide a valid news topic."

    query = f"Latest news about {topic.strip()}"
    return search_recent_news(query, top_k=top_k)