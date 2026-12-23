import logging
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo

from backstory.sources import read_all_sources

LOCAL_TZ = ZoneInfo("America/Sao_Paulo")  # only for display: all logic runs in UTC


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # hide one INFO line per request

    with Path("config/sources.toml").open("rb") as f:  # tomllib needs binary mode
        config = tomllib.load(f)

    articles, failures = read_all_sources(config["sources"], config["defaults"])

    for article in articles:
        local_date = article.publication_date.astimezone(LOCAL_TZ)
        print(f"{article.source:15} | {local_date:%d/%m %H:%M} | {article.title}")

    print(f"\n{len(articles)} articles from the last 24 h")
    for failure in failures:
        print(f"Warning: {failure.source} failed ({failure.reason})")


if __name__ == "__main__":
    main()
