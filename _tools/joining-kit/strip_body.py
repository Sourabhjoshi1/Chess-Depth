# Returns a copy of a kit page with only its header and footer: every text block and path whose
# position falls in the body area (between the header rule and the footer rule) is removed.
from pypdf.generic import ContentStream, NameObject
H = 841.8898
TOP_KEEP, BOTTOM_KEEP = H - 56, H - 797     # keep y above TOP_KEEP (header) and below BOTTOM_KEEP (footer)
PAINT = {b'f', b'F', b'f*', b'S', b's', b'B', b'B*', b'b', b'b*', b'n'}
PATH = {b'm', b'l', b'c', b'v', b'y', b're', b'h'}

def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3], a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]
def apply(m, x, y): return m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5]
def keep_y(y): return y > TOP_KEEP or y < BOTTOM_KEEP

def strip(page, reader):
    cs = ContentStream(page.get_contents(), reader)
    out, ctm, stack = [], [1, 0, 0, 1, 0, 0], []
    textblock, text_keep, path, path_y = None, False, [], []
    for operands, op in cs.operations:
        if textblock is not None:
            textblock.append((operands, op))
            if op == b'Tm':
                x, y = apply(ctm, float(operands[4]), float(operands[5])); text_keep = text_keep or keep_y(y)
            if op == b'ET':
                if text_keep: out.extend(textblock)
                textblock = None
            continue
        if op == b'BT': textblock, text_keep = [(operands, op)], False; continue
        if op in PATH:
            path.append((operands, op))
            if op == b're': path_y += [apply(ctm, float(operands[0]), float(operands[1]))[1], apply(ctm, float(operands[0]), float(operands[1]) + float(operands[3]))[1]]
            elif len(operands) >= 2: path_y.append(apply(ctm, float(operands[-2]), float(operands[-1]))[1])
            continue
        if op in PAINT:
            if path and all(keep_y(y) for y in path_y): out.extend(path + [(operands, op)])
            path, path_y = [], []
            continue
        if op == b'q': stack.append(ctm[:])
        elif op == b'Q': ctm = stack.pop() if stack else ctm
        elif op == b'cm': ctm = mul([float(v) for v in operands], ctm)
        out.append((operands, op))
    cs.operations = out
    page.replace_contents(cs)
    return page
