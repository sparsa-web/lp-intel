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
U=datetime.date.fromisoformat(upd); CUT=U-datetime.timedelta(days=365)
def when(t):
    m,dd=dkey(t)
    if m==0: return None
    y=U.year if m<=U.month else U.year-1
    return datetime.date(y,m,dd or calendar.monthrange(y,m)[1])
def keep(t):
    w=when(t); return w is not None and CUT<=w<=U


WEB=json.load(open('websites.json'))
def gl(n):
    u=WEB.get(n); return f'<a href="{u}" target="_blank" rel="noopener noreferrer">{e(n)}</a>' if u else e(n)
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
            out+=f'<tr{cls} data-s="{e((r["gp"]+" "+f+" "+lp+" "+st).lower())}"><td class="d">{dstr(dt)}</td><td class="g">{gl(r["gp"]) if n==0 else ""}</td><td class="f">{e(f)}</td><td class="l">{e(lp)}</td><td class="s">{e(st)}</td><td class="o" title="{e(dt)}">{e(src or dt)}</td></tr>'
    return out+'</tbody></table>'
def t3():
    rs=sorted([r for r in d['s3'] if keep(r['text'])],key=lambda r:when(r['text']),reverse=True)
    o='<table><thead><tr><th>Date</th><th>Manager</th><th colspan=4>Raise</th></tr></thead><tbody>'
    for r in rs: o+=f'<tr class="first" data-s="{e((r["gp"]+" "+r["text"]).lower())}"><td class="d">{dstr(r["text"])}</td><td class="g">{gl(r["gp"])}</td><td class="f" colspan=4>{e(r["text"])}</td></tr>'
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
        wk+=f'<tr data-s="{e((x["gp"]+" "+x["line"]).lower())}"><td class="d">{dd}</td><td class="g">{gl(x["gp"])}</td><td class="f">{e(x["line"])}</td></tr>'
wk+='</tbody></table><div class="foot">Items first added to the page in the past 7 days, grouped by section. Date shown is the deal / announcement date.</div>'
tabs=[("new","Added this week",len(nw),wk),("s1","LP Commitments",cnt("s1"),table(P["s1"])),("s2","Under Review",cnt("s2"),table(P["s2"])),
 ("s3","Form D / Raises",n3,T3),("s4a","Raising",cnt("s4a"),table(P["s4a"],("Date","Manager","Fund / target","","Strategy","Source"))),
 ("s4b","Closes",cnt("s4b"),table(P["s4b"],("Date","Manager","Fund / size","","Strategy","Source"))),("s5","Spinouts",cnt("s5"),table(P["s5"],("Date","Manager","Fund / size","Background","Strategy","Source")))]
stats="".join(f'<div><strong>{v}</strong><span>{l}</span></div>' for v,l in [(len(nw),"Added in past 7 days"),(cnt("s1")+cnt("s2"),"LP commitments"),(cnt("s4a"),"Funds raising"),(cnt("s4b"),"Final closes, last 12 months"),(n3,"New Form D raises"),(U.strftime("%b %d, %Y").replace(" 0"," "),"Last updated")])
nav="".join(f'<button data-t="{k}"{" class=on" if k=="new" else ""}>{n} <i>{c}</i></button>' for k,n,c,_ in tabs)
panes="".join(f'<div class="pane{" on" if k=="new" else ""}" id="p-{k}">{h}</div>' for k,n,c,h in tabs)
css="""
:root{--bg:#fff;--c:#fff;--ink:#1a1a1a;--mut:#666;--line:#d9d9d9;--acc:#1f3864;--chip:#f3f4f6;--grn:#1a1a1a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:12.5px/1.4 Arial,Helvetica,sans-serif}
header{padding:18px 24px 12px;display:flex;align-items:center;gap:18px;flex-wrap:wrap;border-bottom:2px solid var(--acc);max-width:1200px;margin:0 auto}
header h1{margin:0;font:700 22px Georgia,'Times New Roman',serif;color:var(--acc);letter-spacing:0}header span{font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
header .sub{font-size:12px;color:var(--mut);margin-top:3px;text-transform:none;letter-spacing:0}header .updx{margin-left:auto;text-align:right;border:1px solid var(--acc);border-left:4px solid var(--acc);padding:5px 12px;border-radius:2px;background:#f6f8fb}header .upd b{display:block;font-size:10px;color:var(--mut);text-transform:uppercase;letter-spacing:.08em;font-weight:600}header .upd em{font:700 17px Georgia,serif;color:var(--acc);font-style:normal}header .asof{font-size:12px;color:var(--mut);margin-top:6px}header .asof b{color:var(--acc);font-size:13px}.stats{display:flex;flex-wrap:wrap;max-width:1200px;margin:0 auto;padding:10px 24px;gap:0;border-bottom:1px solid var(--line)}.stats div{flex:1;min-width:120px;padding:4px 14px;border-left:1px solid var(--line)}.stats div:first-child{border-left:0;padding-left:0}.stats strong{display:block;font:700 20px Georgia,serif;color:var(--acc)}.stats span{font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut)}.bar .upd2{margin-left:auto;align-self:center;font-size:12px;color:var(--mut);white-space:nowrap}.bar .upd2 b{color:var(--acc)}header .dl{margin-left:auto;align-self:flex-start;border:1px solid var(--acc);background:var(--acc);color:#fff;text-decoration:none;border-radius:2px;padding:5px 10px;font-size:12px;font-weight:600}header input{margin-left:0;align-self:flex-start;border:1px solid var(--line);border-radius:2px;padding:4px 8px;font-size:12px;min-width:170px;font-family:inherit}
.bar{max-width:1200px;margin:0 auto;display:flex;gap:0;padding:0 24px;overflow-x:auto;border-bottom:1px solid var(--line)}
.bar button{border:0;background:none;color:var(--mut);font:600 12px Arial,Helvetica,sans-serif;padding:10px 14px 9px 0;margin-right:14px;cursor:pointer;border-bottom:2px solid transparent;white-space:nowrap}
.bar button i{font-style:normal;color:#999;font-weight:400;margin-left:4px}
.bar button.on{color:var(--acc);border-bottom-color:var(--acc)}
main{max-width:1200px;margin:0 auto;padding:12px 24px 30px}.pane{display:none;overflow:auto;max-height:calc(100vh - 110px)}.pane.on{display:block}
table{width:100%;border-collapse:collapse}th{position:sticky;top:0;background:#fff;text-align:left;font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--acc);padding:6px 8px 6px 0;border-bottom:1.5px solid var(--acc)}
td{padding:4px 8px 4px 0;vertical-align:top;border-bottom:1px solid #ececec}tr.first td{border-top:0}
td.d{white-space:nowrap;color:var(--ink);width:62px;font-variant-numeric:tabular-nums}td.g{font-weight:700;width:190px;color:var(--acc)}td.f{font-weight:600}td.l{color:var(--ink)}td.s,td.o{color:var(--mut)}td.o{font-size:11px;max-width:190px}
td.g a{color:var(--acc);text-decoration:none}td.g a:hover{text-decoration:underline}tbody tr:hover{background:#f7f8fa}.hide{display:none}
tr.band td{background:#f3f4f6;color:var(--acc);font-weight:700;font-size:10.5px;text-transform:uppercase;letter-spacing:.07em;padding:5px 8px;border-top:1px solid var(--line)}tr.band i{font-style:normal;color:#888;margin-left:4px;font-weight:400}.foot{color:var(--mut);font-size:11px;padding:8px 0;font-style:italic}
@media(max-width:760px){td.o,th:last-child,td.s,th:nth-child(5){display:none}td.g{width:auto}th:nth-child(2),td.g{min-width:110px}header,main,.bar,.stats{padding-left:12px;padding-right:12px}}
"""
js="""var B=document.querySelectorAll('.bar button'),P=document.querySelectorAll('.pane');
B.forEach(function(b){b.onclick=function(){B.forEach(x=>x.classList.remove('on'));P.forEach(x=>x.classList.remove('on'));b.classList.add('on');document.getElementById('p-'+b.dataset.t).classList.add('on')}});
document.getElementById('q').oninput=function(){var v=this.value.toLowerCase();document.querySelectorAll('tr[data-s]').forEach(function(r){r.classList.toggle('hide',!!v&&r.dataset.s.indexOf(v)<0)})}"""

# ---- Excel export (same filtered data as the page) ----
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
wb=Workbook(); wb.remove(wb.active)
def sheet(name,heads,rows,widths):
    ws=wb.create_sheet(name); ws.append(heads)
    for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="1F3864")
    for r in rows: ws.append(r)
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
def xrows(rows):
    out=[]
    for r in rows:
        for i in r['items']:
            f,lp,st,dt=i if len(i)==4 else (i[0],"",i[1],i[2])
            out.append([when(dt),r['gp'],f,lp,st,dt])
    return out
H=["Date","Manager","Fund / size","LP","Strategy","Source / date text"]; W=[12,28,50,40,32,32]
sheet("Added this week",["Section","Deal date","Manager","What was added"],[[FULL[x['section']],when(x['line']) or datetime.date.fromisoformat(x['date']),x['gp'],x['line']] for x in nw],[28,12,28,90])
sheet("LP Commitments",H,xrows(P["s1"]),W); sheet("Under Review",H,xrows(P["s2"]),W)
sheet("Form D Raises",["Date","Manager","Raise"],[[when(r['text']),r['gp'],r['text']] for r in sorted([r for r in d['s3'] if keep(r['text'])],key=lambda r:when(r['text']),reverse=True)],[12,28,90])
sheet("Raising",["Date","Manager","Fund / target","","Strategy","Source / date text"],xrows(P["s4a"]),W)
sheet("Closes",["Date","Manager","Fund / size","","Strategy","Source / date text"],xrows(P["s4b"]),W)
sheet("Spinouts",["Date","Manager","Fund / size","Background","Strategy","Source / date text"],xrows(P["s5"]),W)
for ws in wb:
    for row in ws.iter_rows(min_row=2,max_col=1 if ws.title not in("Added this week",) else 2):
        for c in row:
            if isinstance(c.value,datetime.date): c.number_format="mmm d, yyyy"
wb.save('LPIntel.xlsx')
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>LPIntel</title><style>{css}</style></head><body>
<header><div class="ttl"><h1>LPIntel</h1><div class="sub">US private equity &amp; private credit · fundraising, LP commitments and spinouts</div></div><a class="dl" href="LPIntel.xlsx" download>Export to Excel</a><input id="q" type="search" placeholder="Search…"></header>
<div class="bar">{nav}<span class="upd2">Last updated <b>{e(U.strftime("%b %d, %Y").replace(" 0"," "))}</b></span></div><main>{panes}</main><script>{js}</script></body></html>"""
open('index.html','w').write(page); print("built",len(page))
