import sys, glob
from PIL import Image
def sheet(prefix, idx, name, cols=4):
    fs = sorted(glob.glob(prefix + '-*.png'))
    ims = [Image.open(fs[i]) for i in idx if i < len(fs)]
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    c = Image.new('RGB', (w * cols + 10 * (cols - 1), h * rows + 10 * (rows - 1)), 'grey')
    for k, im in enumerate(ims): c.paste(im, ((k % cols) * (w + 10), (k // cols) * (h + 10)))
    c.save(name)
if __name__ == "__main__":
    p, a, b, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sheet(p, range(a, b), n)
