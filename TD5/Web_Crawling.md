# TD5: Web Crawling

**Lesson:** Lecture 7 — Web Crawling  
**Date:** December 1, 2026

## What did I learn?

I learned that web crawling is the process of automatically collecting web pages and their links so a search engine can build and update its index. A crawler does more than download pages: it must find useful pages efficiently, follow each website’s rules, and revisit pages when they change.

## How does a crawler work?

1. It starts with one or more seed URLs.
2. It looks up the website’s IP address, often using DNS or a cache of recent DNS results.
3. It checks the website’s `robots.txt` rules before accessing pages.
4. It downloads a page, usually over HTTP, and handles redirects when the page has moved.
5. It extracts the page text and links. The text can go to the search indexer, while new links are added to a URL frontier or priority queue for later crawling.
6. It stores downloaded pages in an archive. During post-processing, it follows instructions such as `noindex` (do not index this page) and `nofollow` (do not follow this link).

## What makes a crawler effective?

A crawler needs **robustness** so it can avoid getting stuck in traps, and **politeness** so it respects website limits and access rules. It should also be scalable across machines, use computing and network resources efficiently, prioritize useful pages, keep information fresh, and be modular enough to support new formats and protocols.

The lecture also showed why managing URLs is difficult at a large scale. At an average of 64 bytes per URL, storing URLs for 8 billion pages takes roughly half a terabyte before extra queue information is included.

## My reflection

I learned that a search engine crawler must balance speed with responsible access. It needs to collect useful and current pages while respecting website instructions and managing a very large number of URLs.
