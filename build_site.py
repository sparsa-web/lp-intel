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

def chip(t):
    m,dd=dkey(t)
    mn="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[m-1] if m else "—"
    return f'<span class="dt"><b>{mn}</b>{dd if dd else ""}</span>'
def row(it):
    if len(it)==4: f,lp,st,dt=it; meta=f'<span class="lp">{e(lp)}</span><span class="st">{e(st)}</span>'
    else: f,st,dt=it; meta=f'<span class="st">{e(st)}</span>'
    return f'<div class="r">{chip(dt)}<div class="rb"><div class="f">{e(f)}</div><div class="m">{meta}<span class="src">{e(dt)}</span></div></div></div>'
def prep(rows):
    rows=[dict(r,items=sorted([i for i in r['items'] if keep(i[-1])],key=lambda i:when(i[-1]),reverse=True)) for r in rows]
    rows=[r for r in rows if r['items']]
    rows.sort(key=lambda r:(when(r['items'][0][-1]),r['gp'].lower()),reverse=True); return rows
def cards(rows):
    return '<div class="grid">'+"".join(f'<div class="card" data-s="{e((r["gp"]+" "+" ".join(" ".join(i) for i in r["items"])).lower())}"><div class="ch"><span class="gp">{e(r["gp"])}</span><span class="n">{len(r["items"])}</span></div>{"".join(row(i) for i in r["items"])}</div>' for r in rows)+'</div>'
def sec3():
    rs=sorted([r for r in d['s3'] if keep(r['text'])],key=lambda r:when(r['text']),reverse=True)
    return '<div class="grid">'+"".join(f'<div class="card" data-s="{e((r["gp"]+" "+r["text"]).lower())}"><div class="ch"><span class="gp">{e(r["gp"])}</span></div><div class="r">{chip(r["text"])}<div class="rb"><div class="f">{e(r["text"])}</div></div></div></div>' for r in rs)+'</div>',len(rs)
P={k:prep(d[k]) for k in ("s1","s2","s4a","s4b","s5")}
S3,n3=sec3()
cnt=lambda k:sum(len(r['items']) for r in P[k])
cut=(U-datetime.timedelta(days=7)).isoformat()
NAMES=[("s1","LP Commitments"),("s2","Under Review"),("s3","Form D / Raises"),("s4a","Raising"),("s4b","Closes"),("s5","Spinouts")]
full={"s1":"New LP Commitments","s2":"Under Active Review","s3":"Form D / New Raises","s4a":"Media-Reported Launches","s4b":"Recent Final Closes","s5":"Spinouts & Team Departures"}
wk=""; nw=0
for k,n in NAMES:
    for x in sorted([x for x in log if x['section']==k and x['date']>=cut],key=lambda x:x['date'],reverse=True):
        nw+=1; wk+=f'<div class="nw"><span class="tag t-{k}">{e(n)}</span><b>{e(x["gp"])}</b><span>{e(x["line"])}</span><i>{e(x["date"][5:])}</i></div>'
parts=wk.split('<div class="nw">')[1:]
if len(parts)>8: wk='<div class="nw">'+'<div class="nw">'.join(parts[:8])+'<details><summary>Show '+str(len(parts)-8)+' more</summary><div class="nw">'+'<div class="nw">'.join(parts[8:])+'</details>'
wk=wk or '<div class="note">Nothing new added in the past 7 days.</div>'
tiles=[("s1",cnt("s1"),"LP commitments"),("s2",cnt("s2"),"under review"),("s3",n3,"Form D raises"),("s4a",cnt("s4a"),"launches"),("s4b",cnt("s4b"),"closes"),("s5",cnt("s5"),"spinouts")]
tl="".join(f'<a class="tile" href="#{k}"><b>{n}</b><span>{l}</span></a>' for k,n,l in tiles)
def sec(k,title,sub,body):
    return f'<section id="{k}"><div class="sh"><h2>{title}</h2><p>{sub}</p></div>{body}</section>'
body=(sec("s1","New LP Commitments","Disclosure dates; multiple LPs in one fund share a line.",cards(P["s1"]))
 +sec("s2","Under Active Review","Board pipeline items not yet approved or finalized.",cards(P["s2"]))
 +sec("s3","Form D / New Raises","SEC filings and reported raises over $500M, actively fundraising.",S3)
 +sec("s4","Media-Reported Launches & Recent Closes","US managers only; excludes venture and real estate.",
      '<h4>Actively raising</h4>'+cards(P["s4a"])+'<h4>Final closes · past 3 months</h4>'+cards(P["s4b"]))
 +sec("s5","Spinouts & Team Departures","Teams leaving larger firms to launch PE / private credit managers. US, $250M+.",cards(P["s5"])))
css="""
:root{--bg:#f6f7fb;--c:#fff;--ink:#16213a;--mut:#6b7488;--line:#e6e9f1;--acc:#2f5bea;--acc2:#0fa37f;--chip:#eef2ff}
@media(prefers-color-scheme:dark){:root{--bg:#0d1220;--c:#151c30;--ink:#e8ecf7;--mut:#8f9ab3;--line:#232c47;--acc:#7b9bff;--acc2:#3dd6ac;--chip:#1d2744}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,-apple-system,Segoe UI,Helvetica,Arial,sans-serif}
.hero{background:linear-gradient(135deg,#0f1c3d,#1f3a8a 60%,#2f5bea);color:#fff;padding:44px 20px 70px}
.w{max-width:1120px;margin:0 auto;padding:0 20px}
.hero h1{margin:0;font-size:34px;letter-spacing:-.5px}.hero p{margin:6px 0 0;color:#c8d3f5}
.pill{display:inline-block;background:rgba(255,255,255,.14);padding:3px 11px;border-radius:99px;font-size:12px;margin-top:14px;margin-right:6px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:-44px}
.tile{background:var(--c);border:1px solid var(--line);border-radius:14px;padding:14px 16px;text-decoration:none;color:var(--ink);box-shadow:0 6px 20px rgba(15,28,61,.08);transition:.15s}
.tile:hover{transform:translateY(-2px)}.tile b{display:block;font-size:28px;line-height:1.1;color:var(--acc)}.tile span{font-size:12px;color:var(--mut)}
nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);margin-top:22px}
nav .w{display:flex;gap:8px;align-items:center;padding-top:10px;padding-bottom:10px;overflow-x:auto}
nav a{white-space:nowrap;font-size:13px;color:var(--mut);text-decoration:none;padding:5px 11px;border-radius:99px}nav a:hover{background:var(--chip);color:var(--acc)}
nav input{margin-left:auto;min-width:160px;border:1px solid var(--line);background:var(--c);color:var(--ink);border-radius:99px;padding:6px 13px;font-size:13px}
section{margin-top:38px}.sh h2{margin:0;font-size:22px;letter-spacing:-.3px}.sh p{margin:2px 0 14px;color:var(--mut);font-size:13.5px}
h4{margin:20px 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}
.card{background:var(--c);border:1px solid var(--line);border-radius:14px;padding:6px 16px 8px}
.ch{display:flex;justify-content:space-between;align-items:center;padding:10px 0 6px;border-bottom:1px solid var(--line)}
.gp{font-weight:700;font-size:15.5px}.n{background:var(--chip);color:var(--acc);border-radius:99px;font-size:11px;font-weight:700;padding:1px 8px}
.r{display:flex;gap:12px;padding:10px 0;border-bottom:1px dashed var(--line)}.r:last-child{border-bottom:0}
.dt{flex:0 0 46px;height:46px;border-radius:10px;background:var(--chip);color:var(--acc);display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:15px;font-weight:700;line-height:1.05}
.dt b{font-size:10px;text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.f{font-weight:600;font-size:14px}.m{display:flex;flex-wrap:wrap;gap:4px 8px;margin-top:3px;font-size:12.5px;color:var(--mut)}
.lp{color:var(--acc2);font-weight:600}.st:before{content:"· ";}.src{flex-basis:100%;font-size:11.5px;opacity:.8}
.week{background:var(--c);border:1px solid var(--line);border-radius:14px;padding:6px 16px;margin-top:30px}
.week h2{font-size:15px;margin:12px 0 4px}.nw{display:flex;gap:10px;align-items:baseline;padding:8px 0;border-bottom:1px dashed var(--line);font-size:13.5px;flex-wrap:wrap}.nw:last-child{border:0}
.nw i{margin-left:auto;color:var(--mut);font-style:normal;font-size:12px}.nw span:not(.tag){color:var(--mut)}
.tag{font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;padding:2px 8px;border-radius:99px;background:var(--chip);color:var(--acc)}
.note{color:var(--mut);padding:10px 0}footer{margin:50px 0 40px;color:var(--mut);font-size:12px;text-align:center}
.week summary{cursor:pointer;color:var(--acc);font-size:13px;padding:8px 0}.hide{display:none!important}
"""
js="""document.getElementById('q').addEventListener('input',function(){var v=this.value.toLowerCase();document.querySelectorAll('.card').forEach(function(c){c.classList.toggle('hide',v&&c.dataset.s.indexOf(v)<0)})})"""
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title><style>{css}</style></head><body>
<header class="hero"><div class="w"><h1>LPIntel</h1><p>Private markets intelligence for PE &amp; private credit</p>
<span class="pill">US managers</span><span class="pill">Past 90 days · {e(CUT.strftime('%b %d'))} – {e(U.strftime('%b %d'))}</span><span class="pill">Updated {e(upd)}</span></div></header>
<div class="w"><div class="tiles">{tl}</div></div>
<nav><div class="w"><a href="#new">New this week</a>{"".join(f'<a href="#{k}">{n}</a>' for k,n in [("s1","LP Commitments"),("s2","Under Review"),("s3","Form D"),("s4","Launches & Closes"),("s5","Spinouts")])}<input id="q" placeholder="Search managers, LPs…" type="search"></div></nav>
<main class="w"><div class="week" id="new"><h2>Added in the past 7 days <span class="n">{nw}</span></h2>{wk}</div>{body}</main>
<footer>Sections ordered newest first. Every item shows its disclosure date.</footer><script>{js}</script></body></html>"""
open('index.html','w').write(page); print("built",len(page))
