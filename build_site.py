import json,html,sys,datetime
d=json.load(open('data.json'))
meta=d.get("meta",{}); upd=meta.get("updated",datetime.date.today().isoformat()); latest=meta.get("latest",[])
e=html.escape
def items(its,four=True):
    out=[]
    for it in its:
        if len(it)==4: f,lp,st,dt=it; out.append(f"<li><b>{e(f)}</b> — {e(lp)} — {e(st)} — {e(dt)}</li>")
        else: f,st,dt=it; out.append(f"<li><b>{e(f)}</b> — {e(st)} — {e(dt)}</li>")
    return "<ul>"+"".join(out)+"</ul>"
def block(rows): return "".join(f"<h3>{e(r['gp'])}</h3>{items(r['items'])}" for r in sorted(rows,key=lambda r:r['gp'].lower()))
s3="".join(f"<h3>{e(r['gp'])}</h3><ul><li>{e(r['text'])}</li></ul>" for r in sorted(d['s3'],key=lambda r:r['gp'].lower()))
newblock=("<ul>"+"".join(f"<li><b>{e(x['gp'])}</b> — {e(x['line'])}</li>" for x in latest)+"</ul>") if latest else "<div class=\"note\">No new items in the latest run.</div>"
H=lambda t:f'<div class="hd">{t}</div>'
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title>
<style>body{{font:15px/1.45 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#222}}
h1{{color:#14284B;margin:0}}.sub{{color:#666;font-size:13px;margin-bottom:8px}}.hd{{background:#14284B;color:#fff;font-weight:700;padding:7px 10px;margin:22px 0 6px}}
h3{{color:#14284B;font-size:15px;margin:12px 0 2px}}ul{{margin:2px 0 6px 18px;padding:0}}li{{font-size:13.5px}}.note{{color:#666;font-style:italic;font-size:12.5px}}</style></head><body>
<h1>LPIntel — Private Markets Intelligence</h1><div class="sub">PE &amp; Private Credit · US managers · Latest results · Updated {e(upd)}</div>
{H("New in the latest update")}{newblock}
{H("1. New LP Commitments")}<div class="note">Dates are disclosure dates. Multiple LPs in one fund are shown on one line.</div>{block(d['s1'])}
{H("2. New LP Commitments Under Active Review")}{block(d['s2'])}
{H("3. New SEC Form D Filings / New Raises (&gt;$500M, actively fundraising)")}{s3}
{H("4. Media-Reported Fundraising Launches and Recent Closes")}<div class="note">US managers only; excludes venture and real estate.</div>
<h3 style="color:#555">Part A — Actively raising</h3>{block(d['s4a'])}<h3 style="color:#555">Part B — Final closes, past 3 months</h3>{block(d['s4b'])}
</body></html>"""
open('index.html','w').write(page); print("built",len(page))
