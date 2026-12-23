import logging
import os
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo

from backstory.sources import read_all_sources

LOCAL_TZ = ZoneInfo("America/Sao_Paulo")  # only for display: all logic runs in UTC

# Resolved from this file, not from the folder the command runs in:
# src/backstory/main.py -> parents[2] is the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = Path(os.environ.get("BACKSTORY_CONFIG", PROJECT_ROOT / "config" / "sources.toml"))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # hide one INFO line per request

    with CONFIG_PATH.open("rb") as f:  # tomllib needs binary mode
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
