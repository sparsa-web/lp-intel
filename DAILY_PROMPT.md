# LPIntel daily update

Repo contents: data.json (all entries), build_site.py (renders index.html), this file.

1. Read data.json. Set meta.updated to today. There is no fixed reporting window.
2. Search for the most recent items available, newest first, with no date cutoff other than skipping anything already in data.json. Sources: Dakota, P&I, PEI, Buyouts, PE Professional, Within Intelligence, Private Equity List, Bloomberg, WSJ Pro, GP press releases, SEC Form D / formds.com, NYSCRF / PSERS / Oregon / Texas TRS / Virginia RS / CalPERS / CalSTRS / MainePERS board materials. Also run a per-sponsor sweep over the watchlist: Kayne Anderson, Stone Point, Blackstone, TPG, Apollo, WCAS, Quantum, RoundTable, General Atlantic, Butterfly, Arbor, Madison Dearborn, Cerberus, NGP, Kinderhook, MedProperties (exclude: real estate), PPC, AEA, Gridiron, Providence, Nautic, Oaktree, Entrepreneurial Equity Partners, Francisco Partners (no commitments: deal closed), EnCap, ABRY (no CLOs), Audax, plus the other sponsors Sam adds.
3. Add only new, sourced items. Skip anything already in data.json (match on GP + fund).
4. Rules:
   - PE and private credit only. No real estate or CRE, no CLOs, no venture or angel funds.
   - US-headquartered managers only; USD-sized funds only.
   - Entries are keyed by the GP / fund manager; drop anything where the GP is not named.
   - s1/s2 item = [Fund & size, LP, Strategy, Date]; one line per fund when several LPs commit (list LP + amount, comma-separated).
   - s3 = Form D / new raises above $500M, actively fundraising; items must come from Form D data.
   - s4a = media-reported launches [Fund & target, Strategy, "Date (outlet)"]; s4b = final closes in the last 3 months, same format. Reputable outlets only; no 2025 items.
   - Excluded managers: Brookfield and any CRE manager, Lone Star, Francisco Partners commitments.
   - Nothing unsourced. If sources conflict, keep the better-sourced figure.
5. Do not drop old entries by age. Remove an entry only if it is wrong, superseded (e.g. an active raise that has since closed moves from s4a to s4b) or violates the rules. Set meta.latest to this run's new items as [{"gp":..., "line":"Fund — LP — Strategy — Date"}], or [] if none.
6. Run `python3 build_site.py`, commit data.json and index.html, push to main. Commit message: "LPIntel update <date> (+N items)".
7. Do not publish the relationship-manager mapping or watchlist markers. They stay out of the public page.

## Ordering
build_site.py orders the page: new items first, then actionable sections (actively raising, Form D, under review), then commitments, then closes. Within each section the newest date comes first. Always write dates in a parseable form ("Dec 10", "Nov 3 (PEI)") so the sort works.
