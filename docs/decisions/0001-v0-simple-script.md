# 0001. Start the first version with a simple script

Date: 2026-12-18
Status: accepted

## Context

I wanted to start a news project and first imagined a very complete product with many features. I realized it would demand a lot of money, time, research and knowledge that I don't have yet, and that the complexity would make it hard to finish anything.

## Considered options

1. **Build the ambitious version from the start**: news history, context for the reader, personalization and a web interface, running in the cloud with a database and Docker.
   - Pros: no need to redo the architecture later; closer to the final product.
   - Cons: higher financial cost, a long time before anything works end to end, and many new topics at once, which makes it harder to find the cause of a problem.

2. **Start with a minimum viable product and evolve it over time**: a simple script that reads a few sources, asks an LLM to pick 5 stories and emails them to me, with no database, Docker or cloud.
   - Pros: something that works in the first week, low cost, and each new piece can be learned and tested on its own.
   - Cons: parts of the solution will have to be redone later.

## Decision

I chose option 2: start with the minimum viable product and evolve it gradually, adding one capability per version.

## Consequences

**Positive**
- I get a working version early, so I can evaluate whether the idea is useful before investing more.
- The project is split into small steps, which makes it easier to organize and to explain each decision.
- I don't have to deal with the most complex parts (database, containers, cloud) from the start.

**Negative**
- The first version has to be run manually, because there is no scheduling yet.
- The daily history will be stored as JSON files, and I will have to migrate it to a database later.
- Some of the architecture will need to be reworked as the project grows.

I accept these costs: the rework is part of the learning, and I'd rather make it with a working version in hand.