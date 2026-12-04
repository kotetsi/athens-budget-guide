"""Generate small, useful Athens trip-planning pages from editable sample data."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "seo"
BASE_URL = "https://kotetsi.github.io/athens-budget-guide"
DAYS = (2, 3, 5, 7)
BUDGETS_USD = (75, 120, 180)


def slugify(value: str) -> str:
    value = value.lower().replace("€", "eur").replace("$", "usd")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def main() -> None:
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    prices = data["prices"]
    rate = prices["usdPerEurSample"]
    pages: list[tuple[str, str, str]] = []

    for area in data["neighborhoods"]:
        for days in DAYS:
            for budget_usd in BUDGETS_USD:
                budget_eur = budget_usd / rate
                hotel = area["hotelNightEUR"]
                transit = prices["localTransportDaySampleEUR"]
                meals = prices["mealDaySampleEUR"]
                sights = prices["attractionDaySampleEUR"]
                airport = prices["airportMetroSingleEUR"]
                daily_sample = hotel + transit + meals + sights
                remaining = budget_eur - daily_sample
                if remaining >= 35:
                    activity = "a self-guided historic-center walk plus room to consider a paid sight"
                elif remaining >= 0:
                    activity = "a self-guided historic-center walk, with paid sights chosen selectively"
                else:
                    activity = "free outdoor sights and a self-guided historic-center walk; paid entry may exceed this sample budget"

                key = f"{area['id']}-{days}-days-{budget_usd}-usd"
                url = f"{BASE_URL}/seo/{key}/"
                title = f"Athens in {days} days on USD {budget_usd}/day: {area['name']} budget guide"
                description = f"Plan {days} days in Athens on a sample USD {budget_usd} daily budget, staying near the Metro in {area['name']}. Editable planning estimate, not live prices."
                answer = (
                    f"Stay near {area['metro']} in {area['name']} (editable sample EUR {hotel:.0f}/night); "
                    f"allow sample EUR {airport:.0f} for one airport Metro ride; "
                    f"with USD {budget_usd}/day, plan for {activity}."
                )
                rows = [
                    (f"Stay near {area['metro']} (per night)", f"EUR {hotel:.2f} / USD {hotel * rate:.2f}"),
                    ("Local Metro / transit (per day)", f"EUR {transit:.2f} / USD {transit * rate:.2f}"),
                    ("Meals (per day)", f"EUR {meals:.2f} / USD {meals * rate:.2f}"),
                    ("Sightseeing sample allowance (per day)", f"EUR {sights:.2f} / USD {sights * rate:.2f}"),
                    ("Airport Metro (one ride sample)", f"EUR {airport:.2f} / USD {airport * rate:.2f}"),
                    ("Daily sample total including lodging", f"EUR {daily_sample:.2f} / USD {daily_sample * rate:.2f}"),
                ]
                table = "\n".join(f"<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>" for label, value in rows)
                content = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{esc(url)}">
<style>body{{font:17px/1.6 system-ui,sans-serif;max-width:820px;margin:32px auto;padding:0 20px;color:#172b3a;background:#f6f8f7}}main{{background:white;border:1px solid #d8e2e5;border-radius:16px;padding:26px}}.answer{{background:#edf6f5;padding:18px;border-radius:10px;font-size:1.12rem}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #d8e2e5}}a{{color:#135d75}}.note{{background:#fff8e9;padding:12px;border-left:4px solid #e1a93b}}</style></head>
<body><main><p><a href="{BASE_URL}/">Athens Budget Guide</a></p><h1>{esc(title)}</h1>
<p class="answer">{esc(answer)}</p><p>{esc(area['summary'])} This page estimates a {days}-night stay and is designed to help compare a realistic plan before you book.</p>
<h2>Sample budget comparison</h2><table><tbody>{table}</tbody></table>
<p>At this daily budget, after the sample stay, food and local transit, about EUR {max(0, remaining):.0f} remains per day for extras (before airport transfer and flights). {esc(activity.capitalize())}.</p>
<p class="note">All figures are editable sample assumptions, not verified prices or quotes. Sample exchange rate: EUR 1 = USD {rate:.2f}. Check current fares, lodging prices, attraction schedules and entry prices with official providers.</p>
<p><a href="{BASE_URL}/">Open the interactive trip and daily budget calculator</a></p>
<p><a href="{esc(data['affiliateLinks']['booking'])}">Compare stays</a> · <a href="{esc(data['affiliateLinks']['getYourGuide'])}">Explore tours</a> · <a href="{esc(data['affiliateLinks']['welcomePickups'])}">Check transfers</a></p>
</main></body></html>"""
                output = SITE / key / "index.html"
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(content, encoding="utf-8")
                pages.append((url, title, description))

    index_items = "\n".join(
        f'<li><a href="{esc(url)}">{esc(title)}</a> — {esc(description)}</li>'
        for url, title, description in pages
    )
    (SITE / "index.html").write_text(
        "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>Athens trip budget guides</title>"
        "<style>body{font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:32px auto;padding:0 20px;color:#172b3a}li{margin:12px 0}</style>"
        "<h1>Athens trip budget guides</h1><p>Browse planning pages by neighborhood, trip length and daily budget. Prices are editable sample estimates, not live quotes.</p><ul>"
        + index_items + "</ul><p><a href=\"../../\">Open the interactive calculator</a></p></html>",
        encoding="utf-8",
    )
    sitemap = "\n".join(f"  <url><loc>{esc(url)}</loc></url>" for url, _, _ in pages)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + f"  <url><loc>{BASE_URL}/</loc></url>\n{sitemap}\n</urlset>\n",
        encoding="utf-8",
    )
    print(f"Generated {len(pages)} SEO pages under {SITE} and sitemap.xml")


if __name__ == "__main__":
    main()
