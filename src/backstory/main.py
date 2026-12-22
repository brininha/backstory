import tomllib
from pathlib import Path

from backstory.sources import read_source


def main() -> None:
    with Path("config/sources.toml").open("rb") as f:  # tomllib needs binary mode
        config = tomllib.load(f)

    defaults = config["defaults"]
    articles = []
    for source in config["sources"]:
        found = read_source(source, defaults)
        print(f"{source['name']}: {len(found)} articles")
        articles.extend(found)

    print()
    for article in articles[:10]:
        print(article.source, "|", article.publication_date, "|", article.title)


if __name__ == "__main__":
    main()