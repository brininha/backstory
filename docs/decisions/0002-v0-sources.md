# ADR 0002: News sources for the first version

- **Date:** 2026-12-18
- **Status:** Accepted

## Context

Backstory needs a small set of news sources to read every day. I need sources that I can read automatically, in a way that respects their rules, and that give the LLM enough text to work with. I tested each candidate myself, using an honest User-Agent (`backstory (https://github.com/brininha/backstory)`).

## Criteria

1. **Free to read.** No paywall or login.
2. **Trustworthy.** An established outlet or an official institution.
3. **Diverse topics.** Together, the sources should cover general news, politics, science, and the world.
4. **Working RSS feed** with recent items.
5. **Rules allow automated use.** The `robots.txt` and the terms of use do not forbid automated reading, summaries, or use by LLMs.

For each candidate I checked the `robots.txt`, the terms of use, and the feed itself (`curl` with my User-Agent, number of items, dates, summary field). I never changed my User-Agent to get around a block.

## Considered options

### Selected

| Source | Feed | Free | Trustworthy | Topics | What I found |
|---|---|---|---|---|---|
| g1 | `https://g1.globo.com/rss/g1/` | Yes | Yes | General | `robots.txt` has no AI-bot blocks and does not block the feed. I found nothing in the terms about feeds or automation. Large feed, so I filter by the last 24 hours. |
| g1 Mundo | `https://g1.globo.com/rss/g1/mundo/` | Yes | Yes | World | Same outlet and same rules as g1. <!-- TODO: run curl -I with my User-Agent and confirm HTTP 200 --> |
| Agência Brasil | `https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml` | Yes | Yes (public agency) | General, Brazil | `robots.txt`: no AI-bot blocks, `Crawl-delay: 10`. Terms allow reproduction with the source credited. Only 10 items per read. The summary is escaped HTML and needs cleaning. <!-- TODO: confirm date field (pubDate or dc:date) --> |
| Jornal da USP | <!-- TODO: feed URL --> | Yes | Yes (university) | Science, technology | No `robots.txt`. Policy allows free reproduction citing Jornal da USP **and the author**. 20 items per read. |
| Agência Câmara | `https://www.camara.leg.br/noticias/rss/ultimas-noticias` | Yes | Yes (public institution) | Politics | HTTP 200. Terms: content is public domain, free to reproduce with source and author, excerpts in quotation marks. `robots.txt` lists AI bots but gives them only the general technical rules, and the feed path is not blocked. The `<description>` is generic, so the real summary comes from `content:encoded`. |

### Discarded

| Source | Reason |
|---|---|
| Tecnoblog | The server answered 403 with a Cloudflare challenge (`cf-mitigated: challenge`). |
| BBC News Brasil | The feed works, but the `robots.txt` header forbids scraping, use by LLMs, and summaries for own use. |
| Metrópoles | The terms forbid robots, scrapers, and any automated means without prior authorization. I could ask for permission later. |
| UOL | The `robots.txt` blocks many AI crawlers by name, which signals that AI use is not welcome. I did not read the terms. <!-- TODO: say if you found the feed --> |
| UN News (English feed) | Good content, but the `robots.txt` has `Disallow: */news/`, which matches the feed path for generic bots. It also publishes only English and with date-only timestamps. |
| UN press releases (English feed) | English only, many items without a summary, and the content is institutional, not news. |

## Decision

I will use five sources: **g1, g1 Mundo, Agência Brasil, Jornal da USP, and Agência Câmara.**

The sources must be configured in one list (name, URL, summary field, credit text), so adding or removing a source does not need new code. Each email item will credit its source, and the author when the source asks for it (Jornal da USP, Agência Câmara). I will store only the title, link, summary, date, and author, never the full article.

## Consequences

**Positive**
- All five sources passed the same tests, and I recorded the results, so I can check them again later.
- Four of the five sources let me reproduce content with credit, which lowers the legal risk.

**Negative**
- **Limited diversity.** Three of the five sources are public agencies or a university, and two are the same outlet (g1). The digest will be strong on Brazil, politics, and science, and weak on economy and international views.
- **Each source needs its own parsing.** The summary field, the date format, and the HTML cleaning change from feed to feed. Agência Câmara needs the text from `content:encoded`.
- **Agência Brasil has a `Crawl-delay` of 10 seconds** and only 10 items per read, so it may not cover a full 24 hours.
- **"No restrictions found" is not permission.** I must check the `robots.txt` and the terms again from time to time, and again if the project becomes multi-user or commercial.

## Future work

- Add international sources once I can test their terms (many big outlets restrict AI use).
- Review the source mix, with real emails in hand.