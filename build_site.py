import json,html,re,datetime
d=json.load(open('data.json'))
meta=d.get("meta",{}); upd=meta.get("updated",datetime.date.today().isoformat()); latest=meta.get("latest",[])
e=html.escape
MON={m:i+1 for i,m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
def dkey(t):
    c=[(MON[m],int(dd) if dd else 0) for m,dd in re.findall(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b(?:\s+(\d{1,2})\b)?",t)]
    if c: return max(c)
    q=re.search(r"\bQ([1-4])\b",t)
    return ((int(q.group(1))-1)*3+1,0) if q else (0,0)
def line(it):
    if len(it)==4: f,lp,st,dt=it; return f"<li><b>{e(f)}</b> — {e(lp)} — {e(st)} — {e(dt)}</li>"
    f,st,dt=it; return f"<li><b>{e(f)}</b> — {e(st)} — {e(dt)}</li>"
def block(rows):
    rows=[dict(r,items=sorted(r['items'],key=lambda i:dkey(i[-1]),reverse=True)) for r in rows]
    rows.sort(key=lambda r:(max(dkey(i[-1]) for i in r['items']),r['gp'].lower()),reverse=False)
    rows.sort(key=lambda r:max(dkey(i[-1]) for i in r['items']),reverse=True)
    return "".join(f"<h3>{e(r['gp'])}</h3><ul>{''.join(line(i) for i in r['items'])}</ul>" for r in rows)
def s3block(rows):
    rows=sorted(rows,key=lambda r:r['gp'].lower()); rows.sort(key=lambda r:dkey(r['text']),reverse=True)
    return "".join(f"<h3>{e(r['gp'])}</h3><ul><li>{e(r['text'])}</li></ul>" for r in rows)
H=lambda t:f'<div class="hd">{t}</div>'
new=("<ul>"+"".join(f"<li><b>{e(x['gp'])}</b> — {e(x['line'])}</li>" for x in latest)+"</ul>") if latest else '<div class="note">No new items in the latest run.</div>'
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title>
<style>body{{font:15px/1.45 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#222}}
h1{{color:#14284B;margin:0}}.sub{{color:#666;font-size:13px;margin-bottom:8px}}.hd{{background:#14284B;color:#fff;font-weight:700;padding:7px 10px;margin:22px 0 6px}}
h3{{color:#14284B;font-size:15px;margin:12px 0 2px}}ul{{margin:2px 0 6px 18px;padding:0}}li{{font-size:13.5px}}.note{{color:#666;font-style:italic;font-size:12.5px}}</style></head><body>
<h1>LPIntel — Private Markets Intelligence</h1><div class="sub">PE &amp; Private Credit · US managers · Latest results · Updated {e(upd)} · Most recent first, actionable sections on top</div>
{H("New in the latest update")}{new}
{H("Actionable: funds actively raising (media-reported)")}<div class="note">US managers only; excludes venture and real estate.</div>{block(d['s4a'])}
{H("Actionable: new SEC Form D filings / new raises (&gt;$500M)")}{s3block(d['s3'])}
{H("Actionable: LP commitments under active review")}{block(d['s2'])}
{H("New LP commitments")}<div class="note">Dates are disclosure dates. Multiple LPs in one fund are shown on one line.</div>{block(d['s1'])}
{H("Recent final closes (reference)")}{block(d['s4b'])}
</body></html>"""
open('index.html','w').write(page); print("built",len(page))
