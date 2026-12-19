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


MN="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def dstr(t):
    m,dd=dkey(t); return f"{MN[m-1]} {dd}" if m and dd else (MN[m-1] if m else "—")
def prep(rows):
    rows=[dict(r,items=sorted([i for i in r['items'] if keep(i[-1])],key=lambda i:when(i[-1]),reverse=True)) for r in rows]
    rows=[r for r in rows if r['items']]
    rows.sort(key=lambda r:(when(r['items'][0][-1]),r['gp'].lower()),reverse=True); return rows
def table(rows,heads=("Date","Manager","Fund / size","LP","Strategy","Source")):
    out=f'<table><thead><tr>{"".join(f"<th>{h}</th>" for h in heads)}</tr></thead><tbody>'
    for r in rows:
        for n,i in enumerate(r['items']):
            if len(i)==4: f,lp,st,dt=i
            else: f,st,dt=i; lp=""
            src=re.sub(r"^\s*(Week of )?(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?(\s+\d{1,2})?\s*","",dt).strip(" ()") 
            cls=' class="first"' if n==0 else ''
            out+=f'<tr{cls} data-s="{e((r["gp"]+" "+f+" "+lp+" "+st).lower())}"><td class="d">{dstr(dt)}</td><td class="g">{e(r["gp"]) if n==0 else ""}</td><td class="f">{e(f)}</td><td class="l">{e(lp)}</td><td class="s">{e(st)}</td><td class="o" title="{e(dt)}">{e(src or dt)}</td></tr>'
    return out+'</tbody></table>'
def t3():
    rs=sorted([r for r in d['s3'] if keep(r['text'])],key=lambda r:when(r['text']),reverse=True)
    o='<table><thead><tr><th>Date</th><th>Manager</th><th colspan=4>Raise</th></tr></thead><tbody>'
    for r in rs: o+=f'<tr class="first" data-s="{e((r["gp"]+" "+r["text"]).lower())}"><td class="d">{dstr(r["text"])}</td><td class="g">{e(r["gp"])}</td><td class="f" colspan=4>{e(r["text"])}</td></tr>'
    return o+'</tbody></table>',len(rs)
P={k:prep(d[k]) for k in ("s1","s2","s4a","s4b","s5")}
T3,n3=t3()
cnt=lambda k:sum(len(r['items']) for r in P[k])
cut=(U-datetime.timedelta(days=7)).isoformat()
SEC={"s1":"LP Commitments","s2":"Under Review","s3":"Form D / Raises","s4a":"Raising","s4b":"Closes","s5":"Spinouts"}
nw=[x for x in sorted(log,key=lambda x:x['date'],reverse=True) if x['date']>=cut and x['section'] in SEC]
FULL={"s1":"New LP Commitments","s2":"LP Commitments Under Review","s3":"SEC Form D / New Raises","s4a":"Fund Launches (actively raising)","s4b":"Final Closes","s5":"Spinouts / New Managers"}
wk='<table><thead><tr><th>Deal date</th><th>Manager</th><th>What was added</th></tr></thead><tbody>'
for k in SEC:
    its=[x for x in nw if x['section']==k]
    if not its: continue
    wk+=f'<tr class="band"><td colspan=3>{FULL[k]} <i>{len(its)}</i></td></tr>'
    for x in sorted(its,key=lambda x:(when(x['line']) or datetime.date.fromisoformat(x['date'])),reverse=True):
        dd=dstr(x['line']) if dkey(x['line'])[0] else x['date'][5:].replace("-","/")
        wk+=f'<tr data-s="{e((x["gp"]+" "+x["line"]).lower())}"><td class="d">{dd}</td><td class="g">{e(x["gp"])}</td><td class="f">{e(x["line"])}</td></tr>'
wk+='</tbody></table><div class="foot">Items first added to the page in the past 7 days, grouped by section. Date shown is the deal / announcement date.</div>'
tabs=[("new","Added this week",len(nw),wk),("s1","LP Commitments",cnt("s1"),table(P["s1"])),("s2","Under Review",cnt("s2"),table(P["s2"])),
 ("s3","Form D / Raises",n3,T3),("s4a","Raising",cnt("s4a"),table(P["s4a"],("Date","Manager","Fund / target","","Strategy","Source"))),
 ("s4b","Closes",cnt("s4b"),table(P["s4b"],("Date","Manager","Fund / size","","Strategy","Source"))),("s5","Spinouts",cnt("s5"),table(P["s5"],("Date","Manager","Fund / size","Background","Strategy","Source")))]
nav="".join(f'<button data-t="{k}"{" class=on" if k=="new" else ""}>{n} <i>{c}</i></button>' for k,n,c,_ in tabs)
panes="".join(f'<div class="pane{" on" if k=="new" else ""}" id="p-{k}">{h}</div>' for k,n,c,h in tabs)
css="""
:root{--bg:#f6f7fb;--c:#fff;--ink:#16213a;--mut:#6b7488;--line:#e8ebf2;--acc:#2f5bea;--chip:#eef2ff;--grn:#0b8f6e}
@media(prefers-color-scheme:dark){:root{--bg:#0d1220;--c:#151c30;--ink:#e8ecf7;--mut:#8f9ab3;--line:#232c47;--acc:#7b9bff;--chip:#1d2744;--grn:#3dd6ac}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.35 Inter,-apple-system,Segoe UI,Helvetica,Arial,sans-serif}
header{background:linear-gradient(120deg,#0f1c3d,#2f5bea);color:#fff;padding:10px 18px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
header h1{margin:0;font-size:18px;letter-spacing:-.3px}header span{font-size:11.5px;color:#cdd8f8}header input{margin-left:auto;border:0;border-radius:99px;padding:5px 12px;font-size:12.5px;min-width:180px}
.bar{position:sticky;top:0;z-index:5;background:var(--c);border-bottom:1px solid var(--line);display:flex;gap:2px;padding:0 12px;overflow-x:auto}
.bar button{border:0;background:none;color:var(--mut);font:600 12.5px inherit;font-family:inherit;padding:10px 12px;cursor:pointer;border-bottom:2px solid transparent;white-space:nowrap}
.bar button i{font-style:normal;background:var(--chip);color:var(--acc);border-radius:99px;padding:0 7px;font-size:11px;margin-left:3px}
.bar button.on{color:var(--acc);border-bottom-color:var(--acc)}
main{max-width:1200px;margin:0 auto;padding:10px 12px 30px}.pane{display:none;background:var(--c);border:1px solid var(--line);border-radius:10px;overflow:auto;max-height:calc(100vh - 110px)}.pane.on{display:block}
table{width:100%;border-collapse:collapse}th{position:sticky;top:0;background:var(--c);text-align:left;font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);padding:7px 8px;border-bottom:1px solid var(--line)}
td{padding:4px 8px;vertical-align:top;border-bottom:1px solid var(--line)}tr.first td{border-top:1px solid var(--line)}
td.d{white-space:nowrap;color:var(--acc);font-weight:700;width:62px}td.g{font-weight:700;width:190px}td.f{font-weight:600}td.l{color:var(--grn);font-weight:600}td.s,td.o{color:var(--mut)}td.o{font-size:11.5px;max-width:190px}
tbody tr:hover{background:var(--chip)}.hide{display:none}tr.band td{background:var(--chip);color:var(--acc);font-weight:700;font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;padding:5px 8px}tr.band i{font-style:normal;opacity:.7;margin-left:4px}.foot{color:var(--mut);font-size:11.5px;padding:8px}
@media(max-width:760px){td.o,th:last-child,td.s,th:nth-child(5){display:none}td.g{width:auto}th:nth-child(2),td.g{min-width:110px}}
"""
js="""var B=document.querySelectorAll('.bar button'),P=document.querySelectorAll('.pane');
B.forEach(function(b){b.onclick=function(){B.forEach(x=>x.classList.remove('on'));P.forEach(x=>x.classList.remove('on'));b.classList.add('on');document.getElementById('p-'+b.dataset.t).classList.add('on')}});
document.getElementById('q').oninput=function(){var v=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(function(r){r.classList.toggle('hide',v&&r.dataset.s.indexOf(v)<0)})}"""
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title><style>{css}</style></head><body>
<header><h1>LPIntel</h1><span>PE &amp; private credit · US · {e(CUT.strftime('%b %d'))} – {e(U.strftime('%b %d'))} · updated {e(upd)}</span><input id="q" type="search" placeholder="Search…"></header>
<div class="bar">{nav}</div><main>{panes}</main><script>{js}</script></body></html>"""
open('index.html','w').write(page); print("built",len(page))
