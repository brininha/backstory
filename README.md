# Backstory

> A daily news digest that picks the stories that matter and explains the context behind them.

Backstory reads news from trusted sources, uses an LLM to select the most important stories of the day, and emails you a short digest. Each story comes with the background and key terms you need to follow it.

## Why

Many people avoid the news because they find it demanding or of little use to them [[1]](#references). Beginners face an extra barrier: you want to read about a topic, but you missed how the story started or don't know the vocabulary around it.

Backstory explores one possible remedy: giving each story the context and the glossary needed to follow it. It aims to lower the entry barrier for readers who want to understand a topic but feel lost.

<!-- TODO: check chapters 3 and 7 of the book for passages on difficulty understanding / lack of background, and cite the page. Until then, the context claim stays a project hypothesis. -->

## What it does

The first version is deliberately simple: a script that sends **one user a daily email with 5 stories**.

- Reads a small set of news sources through RSS feeds.
- Keeps only the articles from the last 24 hours.
- Asks an LLM to choose the 5 most important stories, explain each one and define key terms.
- Sends the result by email and saves a daily history as JSON.

Context drawn from previous days arrives in the next version. The digest itself is written in Portuguese, for Brazilian readers; the code and documentation are in English.

## Roadmap

- [ ] Context from previous days and a persistent glossary
- [ ] Multiple users, sign-up and subscriptions
- [ ] Web page for preferences (a configuration file at first)
- [ ] Automatic personalization
- [ ] Audio, multiple perspectives and chat
- [ ] Long-term context (more than one week)

## Status

Work in progress: week 1 (V0).

## References

1. Toff, B., Palmer, R., & Nielsen, R. K. (2023). *Avoiding the News: Reluctant Audiences for Journalism*. Columbia University Press.