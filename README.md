# Backstory

> A daily news digest that picks the stories that matter and explains the context behind them.

Backstory reads news from trusted sources, selects the most important stories with an LLM, and sends you a short email that includes the background you need to follow each one: what happened before, and what the key terms mean.

## Why

Many news readers, especially beginners, run into the same problem: you want to read about a topic, but you missed the beginning of the story or don't know the vocabulary. This makes the news hard to follow and discourages people from reading at all.

Backstory tries to fill that gap by giving each story its context and a glossary of the terms it uses.

<!-- TODO: find a source for the claim above, or present it as the personal motivation for the project. -->

## What it does

The first version is deliberately simple: a script that sends **one user a daily email with 5 stories**.

- Reads a small set of news sources through RSS feeds.
- Keeps only the articles from the last 24 hours.
- Asks an LLM to choose the 5 most important stories and explain each one.
- Sends the result by email and saves a daily history as JSON.

Context drawn from previous days arrives in next version. The digest itself is generated in Portuguese, for Brazilian readers; the code and documentation are in English.

## Roadmap

- [ ] Multiple users, sign-up and subscriptions
- [ ] Web page for preferences (configuration file at first)
- [ ] Automatic personalization
- [ ] Audio, multiple perspectives and chat
- [ ] Long-term context (more than one week)

## Status

Work in progress: week 1 (V0).