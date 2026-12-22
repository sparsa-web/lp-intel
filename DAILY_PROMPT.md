# LPIntel daily update

Repo contents: data.json (all entries), build_site.py (renders index.html), this file.

1. Read data.json. Set meta.updated to today. There is no fixed reporting window.
2. Search for the most recent items available, newest first, with no date cutoff other than skipping anything already in data.json. Sources: Dakota, P&I, PEI, Buyouts, PE Professional, Within Intelligence, Private Equity List, Bloomberg, WSJ Pro, GP press releases, SEC Form D / formds.com, NYSCRF / PSERS / Oregon / Texas TRS / Virginia RS / CalPERS / CalSTRS / MainePERS board materials. Also run a per-sponsor sweep over the watchlist: Kayne Anderson, Stone Point, Blackstone, TPG, Apollo, WCAS, Quantum, RoundTable, General Atlantic, Butterfly, Arbor, Madison Dearborn, Cerberus, NGP, Kinderhook, MedProperties (exclude: real estate), PPC, AEA, Gridiron, Providence, Nautic, Oaktree, Entrepreneurial Equity Partners, Francisco Partners, EnCap, ABRY (no CLOs), Audax, plus the other sponsors Sam adds.
3. Add only new, sourced items. Skip anything already in data.json (match on GP + fund).
4. Rules:
   - PE and private credit only. No real estate or CRE, no CLOs, no venture or angel funds.
   - US-headquartered managers only; USD-sized funds only.
   - Entries are keyed by the GP / fund manager; drop anything where the GP is not named.
   - s1/s2 item = [Fund & size, LP, Strategy, Date]; one line per fund when several LPs commit (list LP + amount, comma-separated).
   - s3 = Form D / new raises above $500M, actively fundraising; items must come from Form D data.
   - s4a = media-reported launches [Fund & target, Strategy, "Date (outlet)"]; s4b = final closes in the last 12 months, same format. Reputable outlets only; no 2025 items.
   - Excluded managers: Brookfield and any CRE manager, Lone Star.
   - Nothing unsourced. If sources conflict, keep the better-sourced figure.
5. Do not drop old entries by age. Remove an entry only if it is wrong, superseded (e.g. an active raise that has since closed moves from s4a to s4b) or violates the rules. Log new items in meta.log (see Page format).
6. Run `python3 build_site.py`, commit data.json, index.html and LPIntel.xlsx, push to main. Commit message: "LPIntel update <date> (+N items)".
7. Do not publish the relationship-manager mapping or watchlist markers. They stay out of the public page.

## Page format
build_site.py renders the original layout: five numbered sections, managers ordered by their most recent item (newest first), items newest first within each manager. At the top is "Added in the past 7 days", built from meta.log. For every item you add to data.json, also append {"date":"<today ISO>","section":"s1|s2|s3|s4a|s4b","gp":"...","line":"Fund — LP — Strategy — Date"} to meta.log. Drop log entries older than 30 days.

## Dates
Every item must carry a specific date (month and day, e.g. "Nov 12") plus the outlet or filing. If no exact day is published, write "<Month> (date not published)". Never leave a date blank or use only a status word. Section 3 items need the Form D filing date.

## 12-month window
Every section shows only items dated within the last 12 months (build_site.py filters on the date text at render time; a month-only date counts through the end of that month; items with no parseable date are hidden). When adding items, use dates in the form "Nov 12". Remove entries from data.json that are older than 13 months.

## Section s2 (Under Review)
LP commitments that are recommended/finalist/pending a board vote or legal review (staff or consultant recommendations, upcoming agendas). Item = [Fund & size, LP, Strategy, "Date (status; source)"]. When a pending item is approved, move it to s1; drop it if it is rejected.

## Section 5: Spinouts and team departures
Add managers newly launched by a partner or team leaving a larger PE / private credit firm (media-reported departures, spin-outs, debut funds). Rules: US-headquartered; PE or private credit only (no VC, no real estate); target or raised size at least $250M, unless a senior team (partner level at a $5B+ firm) is named, then include with size "not disclosed". Item = [Fund & size, "Ex-<old firm>: names; seeder/anchor if published", Strategy, "Mon DD (outlet)"]. Put prior firm in the second field; if not published write "prior firm not published". Search for: 'leaves to launch own firm', 'spins out', 'debut fund', 'seeded by', 'new firm founded by former'. Log new items under section "s5".

## Geography
Exclude individual funds that are Europe- or Asia-focused (e.g. "Europe III", "Emerging Companies Asia"). Do not exclude a manager for its location; keep its global or US-focused funds.

## Manager websites
Every manager name on the page links to its official site via websites.json (name -> URL). For any new manager, add its official site only if you verified it in a search result; otherwise leave it unlinked. Never guess a domain.
