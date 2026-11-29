import chess, chess.svg, html
LIGHT,DARK='#eef0fb','#a3aae0'
LOGO='<svg viewBox="0 0 32 32" class="logo"><path fill="currentColor" d="M8 5h3v3h2.5V5h5v3H21V5h3v7.2l-2.4 1.8.9 9H9.5l.9-9L8 12.2zM8.5 24.5h15l1.5 2.5H7zM6 28h20v2.5H6z"/></svg>'
def board_svg(fen, orient=None, lastmove=None, arrows=(), fill=None, size=300, coords=True):
    b=chess.Board(fen)
    if orient is None: orient=b.turn
    return chess.svg.board(b, orientation=orient, lastmove=lastmove, arrows=list(arrows), fill=fill or {}, size=size, coordinates=coords,
        colors={'square light':LIGHT,'square dark':DARK,'square light lastmove':'#fde68a','square dark lastmove':'#f4cf5a','margin':'#ffffff','coord':'#6b7280'})
class Doc:
    def __init__(s, title, extra_css=''):
        s.title=title; s.pages=[]; s.css=extra_css
    def page(s, body, cls='', num=True): s.pages.append((body,cls,num))
    def render(s, path):
        out=[]; n=0
        for body,cls,num in s.pages:
            n+=1
            foot=f'<div class="foot"><span>{LOGO} ChessDepth · {html.escape(s.title)}</span><span>chessdepth.in · info@chessdepth.in · {n}</span></div>' if num else ''
            out.append(f'<section class="page {cls}">{body}{foot}</section>')
        css=open('/home/claude/newpdf/build/base.css').read()+s.css
        open(path,'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(s.title)}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
def to_pdf(html_path, pdf_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(); pg.goto('file://'+html_path); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
        over=pg.eval_on_selector_all('.page','ps=>ps.map((x,i)=>{const k=[...x.querySelectorAll("*")].filter(e=>!e.closest(".foot")&&!e.closest(".cover"));const r=x.getBoundingClientRect();const m=Math.max(0,...k.map(e=>e.getBoundingClientRect().bottom));return [i+1,Math.round(r.bottom-m)]})')
        bad=[o for o in over if o[1]<45]
        print('pages',len(over),'tight/overflowing:',bad)
        pg.pdf(path=pdf_path, format='A4', print_background=True, prefer_css_page_size=True); b.close()
