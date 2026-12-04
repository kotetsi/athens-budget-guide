"""Generate Athens budget landing pages from editable assumptions and official transit fares."""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "seo"
BASE_URL = "https://kotetsi.github.io/athens-budget-guide"
NIGHTS_OPTIONS = (2, 3, 5, 7)
BUDGETS_USD = (75, 120, 180)
DEFAULT_TRAVELERS = 2
DEFAULT_ROOMS = 1


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True, exist_ok=True)

    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    prices = data["prices"]
    rate = prices["usdPerEurSample"]
    airport_return = prices["airportMetroReturnEUR"]
    transit_day = prices["localDailyTicketEUR"]
    pages: list[tuple[str, str, str]] = []

    for area in data["neighborhoods"]:
        for nights in NIGHTS_OPTIONS:
            days = nights + 1
            for budget_usd in BUDGETS_USD:
                budget_eur = budget_usd / rate
                room_total = area["hotelNightEUR"] * DEFAULT_ROOMS * nights
                room_share_per_person_day = room_total / DEFAULT_TRAVELERS / days
                meals_per_person_day = prices["mealDaySampleEUR"]
                transit_per_person_day = transit_day
                sights_per_person_day = prices["attractionDaySampleEUR"]
                airport_per_person = airport_return
                daily_per_person = (
                    room_share_per_person_day
                    + meals_per_person_day
                    + transit_per_person_day
                    + sights_per_person_day
                    + airport_per_person / days
                )
                remaining = budget_eur - daily_per_person
                if remaining >= 35:
                    activity = "a self-guided historic-center walk and room to consider a paid sight"
                elif remaining >= 0:
                    activity = "a self-guided historic-center walk, with paid sights chosen selectively"
                else:
                    activity = "free outdoor sights and careful choices about paid attractions"

                key = f"{area['id']}-{nights}-nights-{budget_usd}-usd"
                url = f"{BASE_URL}/seo/{key}/"
                title = f"Athens for {nights} nights on USD {budget_usd}/day: {area['name']} guide"
                description = (
                    f"Estimate an Athens trip for two sharing one room near the Metro in {area['name']}. "
                    f"{nights} nights and a sample USD {budget_usd} daily budget per person."
                )
                answer = (
                    f"Stay near {area['metro']} in {area['name']} (sample EUR {area['hotelNightEUR']:.0f} "
                    f"per room/night, or about EUR {room_share_per_person_day:.0f} per person/day when "
                    f"two travelers share one room); allow EUR {airport_per_person:.2f} per person for "
                    f"a return airport Metro ticket; at USD {budget_usd}/person/day, plan for {activity}."
                )
                rows = [
                    ("Accommodation", f"EUR {room_total:.2f} total for {DEFAULT_ROOMS} room and {nights} nights"),
                    ("Accommodation share", f"EUR {room_share_per_person_day:.2f} per person/day"),
                    ("Meals", f"EUR {meals_per_person_day:.2f} per person/day (sample)"),
                    ("Local transport", f"EUR {transit_per_person_day:.2f} per person/day (official 24-hour ticket)"),
                    ("Sightseeing", f"EUR {sights_per_person_day:.2f} per person/day (sample allowance)"),
                    ("Airport Metro return", f"EUR {airport_per_person:.2f} per person (official fare)"),
                    ("Estimated daily cost", f"EUR {daily_per_person:.2f} / USD {daily_per_person * rate:.2f} per person"),
                ]
                table = "\n".join(
                    f"<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>"
                    for label, value in rows
                )
                content = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{esc(url)}">
<style>body{{font:17px/1.6 system-ui,sans-serif;max-width:820px;margin:32px auto;padding:0 20px;color:#172b3a;background:#f6f8f7}}main{{background:white;border:1px solid #d8e2e5;border-radius:16px;padding:26px}}.answer{{background:#edf6f5;padding:18px;border-radius:10px;font-size:1.12rem}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #d8e2e5}}a{{color:#135d75}}.note{{background:#fff8e9;padding:12px;border-left:4px solid #e1a93b}}</style></head>
<body><main><p><a href="{BASE_URL}/">Athens Budget Guide</a></p><h1>{esc(title)}</h1>
<p class="answer">{esc(answer)}</p>
<p>{esc(area['summary'])} This example assumes two travelers sharing one room for {nights} nights ({days} trip days). Change the group size, room count and transport choice in the interactive calculator.</p>
<h2>Sample trip budget</h2><table><tbody>{table}</tbody></table>
<p>Against a USD {budget_usd} daily budget per person, this example leaves approximately EUR {remaining:.0f} per person/day for extras if positive, or exceeds the budget by EUR {abs(remaining):.0f} if negative. {esc(activity.capitalize())}.</p>
<p class="note">The airport Metro return ticket and 24-hour city ticket are official OASA fares. Accommodation, meals, sightseeing and the EUR/USD exchange rate are editable planning assumptions, not live prices or quotes. Verify all prices before booking. Official fares: <a href="{esc(data['meta']['transportSource'])}">OASA</a>.</p>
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
        "<h1>Athens trip budget guides</h1><p>Browse planning pages by neighborhood, trip length and daily budget. Each example assumes two travelers sharing one room; adjust the interactive calculator for your group. Figures are estimates, not live quotes.</p><ul>"
        + index_items + f"</ul><p><a href=\"{BASE_URL}/\">Open the interactive calculator</a></p></html>",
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
