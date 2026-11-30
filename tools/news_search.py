import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import requests

GOOGLE_NEWS_URL = "https://news.google.com/rss/search"
DEFAULT_TOP_K = 3
MAX_TOP_K = 5
MAX_ARTICLE_CHARS = 4500

def normalize_top_k(top_k: int = DEFAULT_TOP_K) -> int:
    """Keep top_k between 1 and 5 (default 3)."""
    try:
        value = int(top_k)
    except (TypeError, ValueError):
        return DEFAULT_TOP_K
    return max(1, min(value, MAX_TOP_K))

def fetch_rss(query: str, limit: int = 15):
    """Fetch RSS items from Google News."""
    response = requests.get(
        GOOGLE_NEWS_URL,
        params={
            "q": query,
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en",
        },
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15,
    )
    response.raise_for_status()
    return ET.fromstring(response.content).findall(".//item")[:limit]

def get_article_metadata(item):
    """Extract basic information without downloading the article."""
    source_el = item.find("source")
    return {
        "title": item.findtext("title") or "Untitled",
        "url": item.findtext("link"),
        "source": source_el.text if source_el is not None and source_el.text else "News",
        "published": item.findtext("pubDate"),
    }

def fetch_latest_headlines(query: str = "latest world news", limit: int = 15):
    """Fetch headlines only; no article extraction or AI summarization."""
    try:
        return [get_article_metadata(item) for item in fetch_rss(query, limit)]
    except Exception as e:
        print(f"Headline fetching failed: {e}")
        return []

def process_article(item):
    """Decode Google News URL and extract article content."""
    from gnews_decoder import decode
    from services.article_extractor import extract_article_content

    article = get_article_metadata(item)
    google_url = article["url"]

    try:
        publisher_url = decode(google_url) if google_url else None

        if publisher_url:
            article["url"] = publisher_url
            content = extract_article_content(publisher_url)
            if content and len(content) > MAX_ARTICLE_CHARS:
                content = content[:MAX_ARTICLE_CHARS].rstrip() + "..."
            article["content"] = content
        else:
            article["content"] = None

    except Exception as e:
        print(f"Article processing failed: {e}")
        article["content"] = None

    return article

def search_recent_news(query: str, top_k: int = DEFAULT_TOP_K):
    """Search Google News RSS, decode URLs, and extract article content."""
    if not query or not query.strip():
        return []

    k = normalize_top_k(top_k)

    try:
        items = fetch_rss(query.strip(), limit=k)

        with ThreadPoolExecutor(max_workers=k) as executor:
            articles = list(executor.map(process_article, items))

        return articles

    except requests.RequestException as e:
        print(f"Google News search failed: {e}")
        return []

    except ET.ParseError as e:
        print(f"Invalid RSS response: {e}")
        return []

    except Exception as e:
        print(f"News search failed: {e}")
        return []