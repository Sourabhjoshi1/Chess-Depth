from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from copy import copy
import curricula
FILLS = ["DBEAFE", "DCFCE7", "FEF3C7", "FCE7F3", "EDE9FE", "E0F2FE"]
def build(c, parts, sessions, out):
    wb = load_workbook("/home/claude/b2/ChessDepth_Beginner_II_Curriculum.xlsx"); ws = wb["Curriculum"]; ps = wb["Parts"]
    n = len(sessions); extra = n - 20
    base = [copy(ws.cell(6, k)._style) for k in range(1, 12)]
    tot_styles = {r: [copy(ws.cell(r, k)._style) for k in range(1, 12)] for r in range(26, 33)}
    tot_vals = {r: [ws.cell(r, k).value for k in range(1, 12)] for r in range(26, 33)}
    heights = {r: ws.row_dimensions[r].height for r in range(26, 33)}
    for r in range(6, 40):
        for k in range(1, 12): ws.cell(r, k).value = None
    last = 5 + n
    for i, (p, t, w, note) in enumerate(sessions):
        r = 6 + i; pi = [x[0] for x in parts].index(p)
        for k in range(1, 12):
            ws.cell(r, k)._style = copy(base[k - 1])
            if k <= 4 or k == 11: ws.cell(r, k).fill = PatternFill("solid", fgColor=FILLS[pi])
        ws.cell(r, 1).value = i + 1; ws.cell(r, 2).value = p; ws.cell(r, 3).value = t; ws.cell(r, 4).value = w
        ws.cell(r, 5).value = "Not started"; ws.cell(r, 6).value = "Not started"; ws.cell(r, 7).value = 5; ws.cell(r, 8).value = 6
        ws.cell(r, 9).value = f"=G{r}*H{r}"; ws.cell(r, 11).value = note
        ws.row_dimensions[r].height = ws.row_dimensions[6].height
    for r0 in range(26, 33):
        r = r0 + extra
        for k in range(1, 12):
            ws.cell(r, k)._style = copy(tot_styles[r0][k - 1])
            v = tot_vals[r0][k - 1]
            if isinstance(v, str) and v.startswith("="): v = v.replace("25", str(last))
            ws.cell(r, k).value = v
        ws.row_dimensions[r].height = heights[r0]
    ws.data_validations.dataValidation = []
    dv = DataValidation(type="list", formula1='"Not started,In progress,Done"', allow_blank=True); dv.add(f"E6:F{last}"); ws.add_data_validation(dv)
    ws["A1"] = f"ChessDepth Academy - {c['name']} (rating {c['band']}) Curriculum ({n} Sessions)"
    ws["A2"] = "Prepared by ChessDepth Academy - December 2026"
    # parts sheet
    pst = [copy(ps.cell(2, k)._style) for k in range(1, 5)]; tst = [copy(ps.cell(7, k)._style) for k in range(1, 5)]
    for r in range(2, 12):
        for k in range(1, 5): ps.cell(r, k).value = None
    for i, (a, b, s) in enumerate(parts):
        r = 2 + i
        for k in range(1, 5): ps.cell(r, k)._style = copy(pst[k - 1])
        ps.cell(r, 1).value = a; ps.cell(r, 2).value = b; ps.cell(r, 3).value = s; ps.cell(r, 4).value = f"=COUNTIF(Curriculum!B6:B{last},A{r})"
    r = 2 + len(parts)
    for k in range(1, 5): ps.cell(r, k)._style = copy(tst[k - 1])
    ps.cell(r, 1).value = "Total"; ps.cell(r, 4).value = f"=SUM(D2:D{r-1})"
    wb.properties.title = f"ChessDepth {c['name']} Curriculum"
    wb.save(out)
data = curricula.load()
for c in curricula.COURSES[2:]:
    parts, s = data[c["key"]]
    build(c, parts, s, f"out/ChessDepth_{c['name'].replace(' ', '_')}_Curriculum.xlsx")
print("ok")
