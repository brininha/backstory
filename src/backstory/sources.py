import logging
from datetime import datetime, timezone

import feedparser
from bs4 import BeautifulSoup
from pydantic import AwareDatetime, BaseModel

logger = logging.getLogger(__name__) # errors visualization


class Article(BaseModel):
    link: str
    source: str
    title: str
    summary: str | None = None
    publication_date: AwareDatetime
    author: str | None = None

def clean_html(html: str, max_chars: int = 500) -> str:
    """Turn an HTML fragment into plain text, cut at a word boundary."""
    soup = BeautifulSoup(html, "html.parser")

    # Why finding paragraphs? This skips photo credits and captions,
    # which live in <div> tags at the start of some feeds.
    paragraphs = soup.find_all("p")
    if paragraphs:
        text = " ".join(p.get_text() for p in paragraphs)
    else:
        text = soup.get_text()
    text = " ".join(text.split())  # collapse newlines and repeated spaces

    if len(text) <= max_chars:
        return text
    cut = text[:max_chars].rsplit(" ", 1)[0]  # do not stop in the middle of a word
    return cut + "…"


def _raw_summary(entry, summary_field: str) -> str:
    """Return the raw summary of a feed entry, according to the source config."""
    if summary_field == "content_encoded":
        content = entry.get("content")
        return content[0]["value"] if content else ""
    return entry.get(summary_field, "")


def read_source(source: dict, defaults: dict, feed_text: str | None = None) -> list[Article]:
    """Read one feed and return its articles. Bad items are skipped, not fatal."""
    # feed_text lets tests pass XML directly, without the network.
    feed = feedparser.parse(
        feed_text or source["url"], agent=defaults["user_agent"]
    )
    # error threatment
    if feed.bozo and not feed.entries:
        logger.warning("Could not read feed %s: %s", source["name"], feed.bozo_exception)
        return []

    articles = []
    # colecting articles
    for entry in feed.entries:
        if not entry.get("link") or not entry.get("title") or not entry.get("published_parsed"):
            logger.warning("Skipping item without link/title/date in %s", source["name"])
            continue

        raw = _raw_summary(entry, source["summary_field"])
        summary = clean_html(raw, defaults["summary_max_chars"]) or None

        articles.append(
            Article(
                source=source["name"],
                title=entry.title.strip(),
                link=entry.link,
                summary=summary,
                publication_date=datetime(*entry.published_parsed[:6], tzinfo=timezone.utc),
                author=entry.get("author") if source["include_author"] else None,
            )
        )
    return articles