# Rebuilds pages 4 (levels, progress, certificates) and 6 (fees and class rules) of base.pdf
# in the kit's design, keeping pages 1-3 and 5 and the header and footer of every page.
# Usage: python3 build_pages.py   (reads base.pdf, writes base-india.pdf and base-abroad.pdf)
import io, json, os, copy
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer, Frame, KeepTogether
from reportlab.lib.styles import ParagraphStyle

HERE = os.path.dirname(os.path.abspath(__file__))
GF = os.path.join(HERE, 'fonts') + os.sep
pdfmetrics.registerFont(TTFont('PR', GF + 'Poppins-Regular.ttf'))
pdfmetrics.registerFont(TTFont('PM', GF + 'Poppins-Medium.ttf'))
pdfmetrics.registerFont(TTFont('PB', GF + 'Poppins-Bold.ttf'))
pdfmetrics.registerFont(TTFont('GS', GF + 'EBGaramond-600.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('PR', 0, 0, 'PR'); addMapping('PR', 1, 0, 'PB'); addMapping('PR', 0, 1, 'PR'); addMapping('PR', 1, 1, 'PB')

INK = Color(0.121569, 0.145098, 0.278431); BRASS = Color(0.690196, 0.541176, 0.305882)
BODY = Color(0.168627, 0.184314, 0.270588); MUTED = Color(0.356863, 0.376471, 0.501961)
RULE = Color(0.901961, 0.890196, 0.937255); CARD = Color(0.964706, 0.960784, 0.980392)
CALL = Color(0.933333, 0.94902, 1.0); BAR = Color(0.31, 0.27, 0.90); LINK = Color(0.31, 0.27, 0.90)
W, H = 595.2756, 841.8898; X0, WID = 51.0, 493.3

kick = ParagraphStyle('k', fontName='PM', fontSize=8.5, textColor=BRASS, leading=11)
title = ParagraphStyle('t', fontName='GS', fontSize=27, textColor=INK, leading=31, spaceBefore=4, spaceAfter=6)
body = ParagraphStyle('b', fontName='PR', fontSize=9.4, textColor=BODY, leading=13.8, spaceAfter=3)
small = ParagraphStyle('s', parent=body, fontSize=8.6, leading=12.4, textColor=MUTED)
h2 = ParagraphStyle('h', fontName='PB', fontSize=12.5, textColor=INK, leading=16, spaceBefore=8, spaceAfter=3)
h3 = ParagraphStyle('h3', fontName='PB', fontSize=10, textColor=INK, leading=13, spaceBefore=4, spaceAfter=2)
cell = ParagraphStyle('c', fontName='PR', fontSize=8.9, textColor=BODY, leading=12.2)
cellb = ParagraphStyle('cb', parent=cell, fontName='PB', textColor=INK)
head = ParagraphStyle('hd', fontName='PB', fontSize=9.0, textColor=white, leading=11)
cardh = ParagraphStyle('ch', fontName='PB', fontSize=10.2, textColor=INK, leading=13)
cardb = ParagraphStyle('cbb', fontName='PR', fontSize=8.9, textColor=BODY, leading=12.4)
bul = ParagraphStyle('bu', parent=body, leftIndent=14, bulletIndent=0, spaceAfter=2.5)

def B(t): return Paragraph(t, bul, bulletText='\u2022', bulletFontName='PB', bulletFontSize=11) if False else Paragraph('<font name="PB" color="#B08A4E" size="11">\u2022</font>&nbsp;&nbsp;' + t, ParagraphStyle('bx', parent=body, leftIndent=12, firstLineIndent=-12, spaceAfter=2.5))
def link(u, t=None): return '<font color="#4F45E5">%s</font>' % (t or u)

def table(rows, widths, header=True):
    t = Table(rows, colWidths=widths)
    st = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
          ('TOPPADDING', (0, 0), (-1, -1), 5.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5.5),
          ('LINEBELOW', (0, 0), (-1, -1), 0.6, RULE), ('BOX', (0, 0), (-1, -1), 0.6, RULE)]
    if header: st += [('BACKGROUND', (0, 0), (-1, 0), INK), ('TOPPADDING', (0, 0), (-1, 0), 6.5), ('BOTTOMPADDING', (0, 0), (-1, 0), 6.5)]
    t.setStyle(TableStyle(st)); return t

def cards(items, cols=2):
    rows = []
    for i in range(0, len(items), cols):
        rows.append([[Paragraph(h, cardh), Spacer(1, 3), Paragraph(b, cardb)] for h, b in items[i:i + cols]])
    t = Table(rows, colWidths=[WID / cols] * cols)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), CARD), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 9),
                           ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                           ('INNERGRID', (0, 0), (-1, -1), 3, white)]))
    return t

def callout(text):
    t = Table([[Paragraph(text, ParagraphStyle('cl', parent=body, fontSize=9.3, leading=13.6, spaceAfter=0))]], colWidths=[WID])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), CALL), ('LINEBEFORE', (0, 0), (0, -1), 3, BAR),
                           ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                           ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)]))
    return t

def page4():
    s = [Paragraph('Y O U R &nbsp; P A T H', kick), Paragraph('Levels and progress', title),
         Paragraph('There are nine levels in four stages, the same in one-to-one and group classes. The coach places you after the demo class. The rating bands are a guide and can be online or FIDE ratings.', body), Spacer(1, 4)]
    rows = [[Paragraph(h, head) for h in ('Stage', 'Levels and rating guide', 'What you will learn')],
            [Paragraph('Beginner', cellb), Paragraph('Beginner I (0 to 600)<br/>Beginner II (600 to 800)<br/>20 sessions each', cell),
             Paragraph('The rules and piece values, notation, opening habits, first tactics (forks, pins, skewers), mate in one and two, basic checkmates and simple pawn endgames.', cell)],
            [Paragraph('Intermediate', cellb), Paragraph('Intermediate 1 (800 to 1000)<br/>Intermediate 2 (1000 to 1200)<br/>Intermediate 3 (1200 to 1400)<br/>24 sessions each', cell),
             Paragraph('Calculation with checks, captures and threats, combinations, pawn structures and outposts, key endgames (opposition, Lucena, Philidor) and a simple opening repertoire.', cell)],
            [Paragraph('Advanced', cellb), Paragraph('Advanced 1 (1400 to 1600)<br/>Advanced 2 (1600 to 1800)<br/>Advanced 3 (1800 to 2000)<br/>24 sessions each', cell),
             Paragraph('Deep calculation, attack and defence, typical pawn structures and plans, positional play, a tournament repertoire and advanced endgames.', cell)],
            [Paragraph('Elite', cellb), Paragraph('Elite (2000+)<br/>36 sessions', cell),
             Paragraph('Master-level calculation, material imbalances, opening preparation for specific opponents, title-level endgames and tournament psychology.', cell)]]
    s.append(table(rows, [82, 150, WID - 232]))
    s += [Paragraph('How you move up', h2),
          cards([('1. Learn', 'Live classes with your coach, worksheets and concept books, and an AI-generated summary after every class.'),
                 ('2. Practise', 'Homework, the Chess Lab and games against other students.'),
                 ('3. Test', 'A quiz every eight sessions, and level quizzes in your Student Area.'),
                 ('4. Move up', 'You go to the next level when the quizzes and your games show you are ready.')]),
          Paragraph('Give progress time', h2),
          Paragraph('Chess is a rewarding but difficult game, and real progress comes step by step. We kindly ask students and parents to plan for <b>at least 3 to 6 months</b> with ChessDepth. One level alone takes about three months, and this time lets the student build strong habits and lets the coach understand their game and guide them well. Every student improves at their own pace, and regular classes and practice make the biggest difference.', body),
          Paragraph('This is our recommendation, not a binding commitment. Fees stay monthly, and the rules on page 6 still apply.', small),
          Paragraph('Certificates', h2),
          Paragraph('When you finish a level, such as Beginner I, Beginner II, Intermediate 1, 2 or 3, Advanced 1, 2 or 3 or Elite, ChessDepth Academy issues you a <b>certificate of completion</b> for that level. A level is finished when you have completed its classes and your coach confirms you are ready to move up.', body),
          Spacer(1, 6),
          callout('<b>For parents:</b> after every class you get an AI-generated summary of what was covered and what to practise, and after each quiz we tell you what your child did well and what we will work on next. You are welcome to message the coach on WhatsApp at any time.')]
    return s

REGION = 'india'   # set by __main__: 'india' or 'abroad'
# Bank details are kept out of the public repository: put them in private.json (git-ignored), e.g.
# {"bank": "ICICI Bank, account <b>...</b>, IFSC <b>...</b>"}. Without it the India kit shows the UPI ID only.
PRIVATE = json.load(open(os.path.join(HERE, 'private.json'))) if os.path.exists(os.path.join(HERE, 'private.json')) else {}

def page6():
    india = REGION == 'india'
    one = 'From \u20b95,600 (depends on the coach)' if india else 'From US$99 (depends on the coach)'
    grp = '\u20b92,999' if india else 'US$59'
    s = [Paragraph('T H E &nbsp; P R A C T I C A L &nbsp; P A R T', kick), Paragraph('Fees, payment and class rules', title)]
    rows = [[Paragraph(h, head) for h in ('Format', 'Fee per month', 'Includes')],
            [Paragraph('One-to-One Personalised Training', cellb), Paragraph(one, cell), Paragraph('8 to 10 live classes, a summary after every class, worksheets, quizzes, Chess Lab', cell)],
            [Paragraph('Group Classes (2 to 4 students)', cellb), Paragraph(grp, cell), Paragraph('8 to 10 live classes, a summary after every class, worksheets, quizzes, Chess Lab', cell)]]
    s.append(table(rows, [175, 150, WID - 325]))
    s.append(Paragraph('These are the fees for students living in India.' if india else 'These are the fees for every student living outside India, including Indian families abroad.', small))
    s += [Paragraph('How to pay', h2),
          B('Fees are paid monthly, in advance, with no registration fee.'),
          B('Pay by UPI to <b>chessdepth@ybl</b>' + (', or by bank transfer: ' + PRIVATE['bank'] if PRIVATE.get('bank') else '') + '.') if india else
          B('Pay with Wise in your own currency, by card or bank transfer: ' + link('wise.com/pay/business/sourabhjoshi1')),
          B('Then upload the screenshot at ' + link('www.chessdepth.in/register') + ' or send it on WhatsApp.'),
          Paragraph('Attendance and missed classes', h2),
          Paragraph('One-to-one classes', h3),
          B('Tell us at least 12 hours before a class and we will move it to another time in the same month (or the next month if the month is ending).'),
          B('Classes cancelled with less than 12 hours\u2019 notice, or missed without notice, count as taken, except in a real emergency such as illness.'),
          Paragraph('Group classes', h3),
          B('Group classes follow a fixed weekly timetable for the whole batch, so they cannot be moved for one student. Please attend every class.'),
          B('A missed group class is <b>not carried forward</b> and is not refunded.'),
          B('Your coach may cover the missed topic, for example in an extra class, but this depends on the individual coach and is not guaranteed.'),
          Paragraph('For everyone', h3),
          B('If we cancel a class, or your coach is unavailable, we always reschedule it or carry it forward at no cost.'),
          Paragraph('Pausing, stopping and refunds', h2),
          B('One-to-one students can <b>pause</b> for exams, travel or illness. Unused classes stay available for up to 60 days.'),
          B('You can <b>stop</b> at the end of any month. Just tell us before the next month\u2019s payment.'),
          B('<b>Full refund</b> if you cancel before your first class of the paid month. After classes have started, that month\u2019s fee is not refunded; one-to-one students can carry unused classes forward for up to 30 days.'),
          Paragraph('This is a summary. The full policies are at ' + link('www.chessdepth.in/refunds') + ' and ' + link('www.chessdepth.in/terms') + '.', small),
          Paragraph('Need help?', h2)]
    rows = [[Paragraph(a, cellb), Paragraph(b, cell)] for a, b in (('WhatsApp or call', '+91 98230 29262'), ('Email', 'info@chessdepth.in'), ('Website', 'www.chessdepth.in'), ('We reply', 'Within one working day'))]
    s.append(table(rows, [175, WID - 175], header=False))
    return s

def body_page(flow, page_no):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H))
    f = Frame(X0, H - 796, WID, 796 - 62, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, showBoundary=0)
    f.addFromList(flow, c)
    if flow: raise SystemExit('page %d overflows: %d items left' % (page_no, len(flow)))
    c.showPage(); c.save(); return PdfReader(io.BytesIO(buf.getvalue())).pages[0]

if __name__ == '__main__':
    # base.pdf is the design source. Writes base-india.pdf (rupee fees, UPI) and base-abroad.pdf (US$ fees, Wise).
    import strip_body
    for REGION in ('india', 'abroad'):
        w = PdfWriter(clone_from=PdfReader(os.path.join(HERE, 'base.pdf')))
        for idx, flow in ((3, page4()), (5, page6())):
            pg = strip_body.strip(w.pages[idx], w)          # header and footer only
            pg.merge_page(body_page(flow, idx + 1))
        w.add_metadata({'/Title': 'ChessDepth Academy: Student Joining Kit', '/Author': 'ChessDepth Academy'})
        with open(os.path.join(HERE, 'base-%s.pdf' % REGION), 'wb') as fh: w.write(fh)
        print('base-%s.pdf built' % REGION)
