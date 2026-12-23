import logging
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser
import httpx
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


class SourceFailure(BaseModel):
    """A source that could not be read today, and why (shown in the email)."""
    source: str
    reason: str


class FeedError(Exception):
    """The server answered, but the content is not a usable feed."""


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


def fetch_feed(url: str, user_agent: str, timeout: float) -> bytes:
    """Download a feed. Raises httpx.HTTPError on timeout, network error or HTTP 4xx/5xx."""
    response = httpx.get(
        url,
        headers={"User-Agent": user_agent},
        timeout=timeout,
        follow_redirects=True,  # 301/302: feeds move, httpx does not follow by default
    )
    response.raise_for_status()  # turns 403, 404, 429, 5xx into an exception
    return response.content  # bytes: feedparser reads the encoding from the XML itself


def parse_feed(source: dict, defaults: dict, content: bytes | str) -> list[Article]:
    """Turn a downloaded feed into articles. Bad items are skipped, not fatal."""
    feed = feedparser.parse(content)
    # bozo means "something is malformed"; many feeds still have usable items,
    # so it is only fatal when nothing could be read at all.
    if feed.bozo and not feed.entries:
        raise FeedError(f"invalid feed: {feed.bozo_exception}")

    articles = []
    for entry in feed.entries:
        # Some feeds only fill updated_parsed. Both are struct_time in UTC.
        date = entry.get("published_parsed") or entry.get("updated_parsed")
        # Items without a date are dropped: without one we cannot tell if they
        # are from the last 24 h. None of the 5 feeds had such items (2026-12-23),
        # so this warning tells us if that changes.
        if not entry.get("link") or not entry.get("title") or not date:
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
                publication_date=datetime(*date[:6], tzinfo=timezone.utc),
                author=entry.get("author") if source["include_author"] else None,
            )
        )
    return articles


def read_source(source: dict, defaults: dict) -> list[Article]:
    """Download and parse one source. Errors are raised, not hidden."""
    content = fetch_feed(source["url"], defaults["user_agent"], defaults["timeout_seconds"])
    return parse_feed(source, defaults, content)


def _failure_reason(error: Exception, timeout: float) -> str:
    """A short, human-readable reason for the email."""
    if isinstance(error, httpx.TimeoutException):
        return f"no answer after {timeout:g} s"
    if isinstance(error, httpx.HTTPStatusError):
        return f"HTTP {error.response.status_code}"
    if isinstance(error, httpx.RequestError):
        return f"connection error ({type(error).__name__})"
    return str(error)


def filter_recent(articles: list[Article], now: datetime, hours: int = 24) -> list[Article]:
    """Keep articles published in the last `hours`. `now` must be timezone-aware."""
    cutoff = now - timedelta(hours=hours)
    # <= now also drops items dated in the future (wrong timezone in the feed).
    return [a for a in articles if cutoff <= a.publication_date <= now]


def normalize_link(link: str) -> str:
    """Same article, same key: drop tracking params, fragment and trailing slash."""
    parts = urlsplit(link.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query) if not k.lower().startswith("utm_")]
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/"),
        urlencode(query),
        "",  # the #fragment points inside the page, not to another article
    ))


def deduplicate(articles: list[Article]) -> list[Article]:
    """Remove repeated links, keeping the first one, sources earlier in the config win."""
    seen = set()
    unique = []
    for article in articles:
        key = normalize_link(article.link)
        if key not in seen:
            seen.add(key)
            unique.append(article)
    return unique


def read_all_sources(
    sources: list[dict], defaults: dict, now: datetime | None = None
) -> tuple[list[Article], list[SourceFailure]]:
    """Read every source, keep the last 24 h and report the sources that failed."""
    now = now or datetime.now(timezone.utc)
    articles: list[Article] = []
    failures: list[SourceFailure] = []

    for source in sources:
        # The error boundary is one source: only network and feed errors are
        # contained. A bug in my own code (KeyError, TypeError...) still crashes.
        try:
            articles.extend(read_source(source, defaults))
        except (httpx.HTTPError, FeedError) as error:
            reason = _failure_reason(error, defaults["timeout_seconds"])
            logger.warning("Source %s failed: %s", source["name"], reason)
            failures.append(SourceFailure(source=source["name"], reason=reason))

    return deduplicate(filter_recent(articles, now)), failures
