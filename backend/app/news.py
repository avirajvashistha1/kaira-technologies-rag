import time
import xml.etree.ElementTree as ET

import requests

BBC_NEWS_RSS_URL = "http://feeds.bbci.co.uk/news/rss.xml"
REQUEST_TIMEOUT_SECONDS = 10
CACHE_TTL_SECONDS = 300
USER_AGENT = "kaira-rag-bot/1.0"

_cache: dict = {"items": [], "fetched_at": 0.0}


def fetch_bbc_headlines(limit: int = 15) -> list[dict]:
    now = time.time()
    if _cache["items"] and now - _cache["fetched_at"] < CACHE_TTL_SECONDS:
        return _cache["items"][:limit]

    response = requests.get(
        BBC_NEWS_RSS_URL,
        timeout=REQUEST_TIMEOUT_SECONDS,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = []
    for item in root.findall("./channel/item"):
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        if title:
            items.append({"title": title, "link": link})

    if items:
        _cache["items"] = items
        _cache["fetched_at"] = now

    return items[:limit]
