import sys, html, chess, chess.svg
sys.path.insert(0,'.')
from lib import *
CSS='''
.ck{list-style:none;display:grid;gap:2.2mm;margin-top:2.5mm;font-size:9.2pt;color:#374151;line-height:1.45}
.ck li{position:relative;padding-left:6.4mm}
.ck li:before{content:"";position:absolute;left:0;top:.6mm;width:3.8mm;height:3.8mm;border:1.4px solid #0d9488;border-radius:1mm}
.bl{list-style:none;display:grid;gap:2mm;margin-top:2.5mm;font-size:9.2pt;color:#374151;line-height:1.5}
.bl li{position:relative;padding-left:5mm}.bl li:before{content:"";position:absolute;left:.8mm;top:2mm;width:1.8mm;height:1.8mm;border-radius:50%;background:#0d9488}
.card{background:#f9fafb;border-radius:3mm;padding:4.5mm 5.5mm;margin-top:4.5mm}
.card h3{display:flex;align-items:center;gap:2mm}
.card h3 span{background:#0f766e;color:#fff;border-radius:1.5mm;font-size:8pt;padding:.6mm 2mm}
.p{font-size:9.4pt;color:#374151;line-height:1.6;margin-top:2.5mm}
.tbl{width:100%;border-collapse:collapse;margin-top:3mm;font-size:8.8pt}
.tbl th{background:#ccfbf1;color:#115e59;text-align:left;padding:2mm 2.5mm;font-weight:700}
.tbl td{border-bottom:1px solid #e5e7eb;padding:2.1mm 2.5mm;color:#374151;vertical-align:top;line-height:1.45}
.warn{border-left:4px solid #f59e0b;background:#fffbeb;border-radius:0 3mm 3mm 0;padding:3.5mm 4.5mm;margin-top:4.5mm;font-size:8.8pt;color:#78350f;line-height:1.5}
.tip{border-left:4px solid #0d9488;background:#f0fdfa;border-radius:0 3mm 3mm 0;padding:3.5mm 4.5mm;margin-top:4.5mm;font-size:8.9pt;color:#134e4a;line-height:1.5}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.say{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:3mm}
.say div{border-radius:3mm;padding:3.5mm 4.5mm;font-size:8.9pt;line-height:1.5}
.say .yes{background:#f0fdf4;color:#14532d}.say .no{background:#fef2f2;color:#7f1d1d}
.say b{display:block;margin-bottom:1mm}
.lines{margin-top:2mm}.lines div{border-bottom:1px solid #d1d5db;height:8mm}
.lab{font-size:8.3pt;font-weight:700;color:#0f766e;margin-top:4mm;text-transform:uppercase;letter-spacing:.08em}
.dg{display:grid;grid-template-columns:repeat(2,1fr);gap:4mm 8mm;margin-top:4mm}
.dg .pz-board svg{width:52mm;height:52mm}
.ex{background:#f9fafb;border-radius:3mm;padding:3mm}
.ex p{font-size:8.6pt;color:#374151;margin-top:1.5mm;line-height:1.45}
.sym{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:3mm}
.sym div{background:#f9fafb;border-radius:3mm;padding:3mm 3.5mm;font-size:8.7pt;color:#374151;line-height:1.4}
.sym b{font-size:15pt;color:#0f766e;display:block}
.ans-kicker{color:#0d9488}
.cover{background-image:linear-gradient(45deg,rgba(255,255,255,.06) 25%,transparent 25%,transparent 75%,rgba(255,255,255,.06) 75%),linear-gradient(45deg,rgba(255,255,255,.06) 25%,transparent 25%,transparent 75%,rgba(255,255,255,.06) 75%),linear-gradient(150deg,#0f766e 0%,#0e7490 100%)!important}
.cover-kicker{color:#99f6e4}.cover-sub,.cover-level{color:#ccfbf1}
.toc-n{background:#ccfbf1;color:#0f766e}
.step>b{background:#0d9488}
.nx{border-left-color:#0d9488}.nx .url{color:#0f766e}
.contact{background:linear-gradient(135deg,#0f766e,#0e7490)}
'''
def esc(s): return s
def cover(d,glyph,kicker,title,sub,topics,level):
    t=''.join(f'<li>{x}</li>' for x in topics)
    d.page(f'''<div class="cover-inner"><div class="cover-top">{LOGO}<span>ChessDepth Academy</span></div>
<div class="cover-glyph">{glyph}</div><p class="cover-kicker">{kicker}</p><h1 class="cover-title">{title}</h1>
<p class="cover-sub">{sub}</p><ul class="cover-topics">{t}</ul><p class="cover-level">{level}</p><p class="cover-url">chessdepth.in</p></div>''','cover',False)
def intro(d,lead,steps,toc,extra=''):
    st=''.join(f'<div class="step"><b>{i+1}</b><div><h3>{a}</h3><p>{b}</p></div></div>' for i,(a,b) in enumerate(steps))
    rows=''.join(f'<li><span class="toc-n">{i+1}</span><span class="toc-t">{a}</span><span class="toc-p">{b}</span></li>' for i,(a,b) in enumerate(toc))
    d.page(f'<h2 class="h2">How to use this guide</h2><p class="lead">{lead}</p><div class="steps">{st}</div><div class="box" style="margin-top:6mm"><h3>What\'s inside</h3><ol class="toc">{rows}</ol></div>{extra}')
def sec(d,n,title,lead,body):
    d.page(f'<p class="ans-kicker">Section {n}</p><h2 class="h2">{title}</h2>'+(f'<p class="lead">{lead}</p>' if lead else '')+body)
def card(title,inner,tag=None): return f'<div class="card"><h3>{f"<span>{tag}</span> " if tag else ""}{title}</h3>{inner}</div>'
def P(t): return f'<p class="p">{t}</p>'
def ck(xs): return '<ul class="ck">'+''.join(f'<li>{x}</li>' for x in xs)+'</ul>'
def bl(xs): return '<ul class="bl">'+''.join(f'<li>{x}</li>' for x in xs)+'</ul>'
def tbl(h,rows): return '<table class="tbl"><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
def say(yes,no): return f'<div class="say"><div class="yes"><b>Try saying</b>{"<br>".join(yes)}</div><div class="no"><b>Try to avoid</b>{"<br>".join(no)}</div></div>'
def lines(n): return '<div class="lines">'+'<div></div>'*n+'</div>'
def closing(d,extra_next):
    nx=''.join(f'<div class="nx"><h3>{a}</h3><p>{b}</p><p class="url">{c}</p></div>' for a,b,c in extra_next)
    d.page(f'''<h2 class="h2">Keep learning with ChessDepth</h2><p class="lead">This guide is free to print, share with your club or school, and use in class. Here is where to go next.</p>
<div class="next">{nx}
<div class="nx"><h3>Free Chess Lab</h3><p>Daily puzzles, tactics, endgames, coordinates training and courses that track your progress.</p><p class="url">chessdepth.in/lab</p></div>
<div class="nx"><h3>More free PDFs</h3><p>Puzzle packs, worksheets, opening guides and a tournament toolkit.</p><p class="url">chessdepth.in/shop</p></div></div>
<div class="contact"><div>{LOGO}<b>Want a coach?</b></div><p>ChessDepth runs live online classes, one-to-one and in small groups, with FIDE-rated coaches, for beginners to tournament players. Book a free demo class at chessdepth.in/contact or write to info@chessdepth.in.</p></div>
<p class="credits">© 2026 ChessDepth. Free to print and share for non-commercial use. Written by the ChessDepth coaching team. This guide gives general information for chess players and families; it is not medical, legal or professional advice.</p>''')
