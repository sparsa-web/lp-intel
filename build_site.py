import json,html,datetime,re
d=json.load(open('data.json'))
meta=d.get("meta",{}); upd=meta.get("updated",datetime.date.today().isoformat()); log=meta.get("log",[])
e=html.escape
import calendar
MON={m:i+1 for i,m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
def dkey(t):
    c=[(MON[m],int(dd) if dd else 0) for m,dd in re.findall(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b(?:\s+(\d{1,2})\b)?",t)]
    if c: return max(c)
    q=re.search(r"\bQ([1-4])\b",t)
    return (min(int(q.group(1))*3,12),0) if q else (0,0)
U=datetime.date.fromisoformat(upd); CUT=U-datetime.timedelta(days=90)
def when(t):
    m,dd=dkey(t)
    if m==0: return None
    y=U.year if m<=U.month else U.year-1
    return datetime.date(y,m,dd or calendar.monthrange(y,m)[1])
def keep(t):
    w=when(t); return w is not None and CUT<=w<=U
def line(it):
    if len(it)==4: f,lp,st,dt=it; return f"<li><b>{e(f)}</b> — {e(lp)} — {e(st)} — {e(dt)}</li>"
    f,st,dt=it; return f"<li><b>{e(f)}</b> — {e(st)} — {e(dt)}</li>"
def block(rows):
    rows=[dict(r,items=sorted([i for i in r['items'] if keep(i[-1])],key=lambda i:when(i[-1]),reverse=True)) for r in rows]; rows=[r for r in rows if r['items']]
    rows.sort(key=lambda r:(r['items'][0] and when(r['items'][0][-1]),r['gp'].lower()),reverse=True)
    return "".join(f"<h3>{e(r['gp'])}</h3><ul>{''.join(line(i) for i in r['items'])}</ul>" for r in rows)
s3="".join(f"<h3>{e(r['gp'])}</h3><ul><li>{e(r['text'])}</li></ul>" for r in sorted([r for r in d['s3'] if keep(r['text'])],key=lambda r:when(r['text']),reverse=True))
H=lambda t:f'<div class="hd">{t}</div>'
cut=(datetime.date.fromisoformat(upd)-datetime.timedelta(days=7)).isoformat()
NAMES=[("s1","1. New LP Commitments"),("s2","2. Under Active Review"),("s3","3. SEC Form D / New Raises"),("s4a","4A. Media-Reported Launches (actively raising)"),("s4b","4B. Recent Final Closes"),("s5","5. Spinouts / Team Departures")]
wk=""
for k,n in NAMES:
    rows=sorted([x for x in log if x['section']==k and x['date']>=cut],key=lambda x:x['date'],reverse=True)
    if rows: wk+=f"<h3>{e(n)}</h3><ul>"+"".join(f"<li><b>{e(x['gp'])}</b> — {e(x['line'])} <span class='note'>(added {e(x['date'])})</span></li>" for x in rows)+"</ul>"
wk=wk or '<div class="note">Nothing new added in the past 7 days.</div>'
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title>
<style>body{{font:15px/1.45 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#222}}
h1{{color:#14284B;margin:0}}.sub{{color:#666;font-size:13px;margin-bottom:8px}}.hd{{background:#14284B;color:#fff;font-weight:700;padding:7px 10px;margin:22px 0 6px}}
h3{{color:#14284B;font-size:15px;margin:12px 0 2px}}ul{{margin:2px 0 6px 18px;padding:0}}li{{font-size:13.5px}}.note{{color:#666;font-style:italic;font-size:12.5px}}</style></head><body>
<h1>LPIntel — Private Markets Intelligence</h1><div class="sub">PE &amp; Private Credit · US managers · Past 90 days ({e(CUT.strftime('%b %d'))} – {e(U.strftime('%b %d'))}) · Updated {e(upd)}</div>
{H("Added in the past 7 days")}{wk}
{H("1. New LP Commitments")}<div class="note">Dates are disclosure dates. Multiple LPs in one fund are shown on one line.</div>{block(d['s1'])}
{H("2. New LP Commitments Under Active Review")}{block(d['s2'])}
{H("3. New SEC Form D Filings / New Raises (&gt;$500M, actively fundraising)")}{s3}
{H("4. Media-Reported Fundraising Launches and Recent Closes")}<div class="note">US managers only; excludes venture and real estate.</div>
<h3 style="color:#555">Part A — Actively raising</h3>{block(d['s4a'])}<h3 style="color:#555">Part B — Final closes, past 3 months</h3>{block(d['s4b'])}
{H("5. Spinouts and Team Departures (new managers)")}<div class="note">Senior team or platform leaving a larger firm to launch a PE / private credit manager. US only, $250M+ target or raise. Prior firm shown where published.</div>{block(d['s5'])}
</body></html>"""
open('index.html','w').write(page); print("built",len(page))
