# Athens Budget Guide

An English-language, static travel budget planner for US and other English-speaking visitors to Athens, Greece.

## Product rule

Every generated guide starts with one concise sentence answering three questions:

1. Where to stay near the Metro, and the sample nightly cost.
2. How to budget for airport transport (and where the visitor enters their own flight estimate).
3. What activities are realistic within the visitor's daily budget.

The interactive homepage then shows an editable cost breakdown and links to travel providers.

## Stack

- Static HTML, CSS and vanilla JavaScript
- JSON data in `data.json`
- Python static-page generator in `generate_pages.py`
- GitHub Actions for generation and deployment
- GitHub Pages hosting

No paid runtime, database, server or AI API is required for the current version. The generator expands reviewed data into static pages; it does not invent or refresh live prices.

## Local preview

Run from the repository root:

```bash
python -m http.server 8000
```

Open http://localhost:8000.

Generate the SEO pages:

```bash
python generate_pages.py
```

## Updating city information and prices

Edit `data.json`. Treat all current amounts as sample planning assumptions until they have been checked against current provider or official information. Update `meta.lastReviewed` after a real review. Do not present sample assumptions as live quotes.

After changes are pushed to `main`, GitHub Actions generates the SEO pages and deploys the site.

## GitHub Pages setup

In the repository, open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**. The workflow is `.github/workflows/seo-pages.yml`.

The expected project-site URL is:

https://kotetsi.github.io/athens-budget-guide/

## Affiliate links

The links in `data.json` are generic provider destinations, not affiliate tracking links. Replace them only with approved tracking URLs after acceptance into each affiliate programme. Disclose affiliate relationships clearly before monetization.

## Important quality rules

- Recheck fares, accommodation assumptions, opening hours and entry prices before publishing factual claims.
- Prefer official sources for transport, tickets and rules.
- Clearly label estimates and currency conversion assumptions.
- Do not publish mass-generated pages that add no distinct value.
- Keep the first answer useful without requiring the visitor to read a long article.
