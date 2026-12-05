# Share images (1200x630) for every Shop product: python3 shop-src/og_images.py
import glob, re, yaml
from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/truetype/google-fonts/Poppins-"; DJ="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
b=lambda s:ImageFont.truetype(F+"Bold.ttf",s); r=lambda s:ImageFont.truetype(F+"Regular.ttf",s)
COL={'worksheets':((79,70,229),(37,99,235)),'plans':((124,58,237),(192,38,211)),'puzzles':((30,27,75),(67,56,202)),'openings':((67,56,202),(8,145,178)),'guides':((15,118,110),(14,116,144))}
def wrap(d,text,font,w):
    out=[];line=''
    for word in text.split():
        t=(line+' '+word).strip()
        if d.textlength(t,font=font)<=w: line=t
        else: out.append(line); line=word
    out.append(line); return out
for f in sorted(glob.glob('_products/*.md')):
    fm=yaml.safe_load(open(f).read().split('---')[1]); slug=f.split('/')[-1][:-3]
    W,H=1200,630; c1,c2=COL[fm['category']]
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for x in range(W): t=x/W; d.line([(x,0),(x,H)],fill=tuple(int(a+(q-a)*t) for a,q in zip(c1,c2)))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for i in range(0,W,42):
        for j in range(0,H,42):
            if (i//42+j//42)%2==0: od.rectangle([i,j,i+41,j+41],fill=(255,255,255,13))
    od.text((W-330,40),fm.get('glyph','♞'),font=ImageFont.truetype(DJ,420),fill=(255,255,255,40))
    im=Image.alpha_composite(im.convert("RGBA"),ov); d=ImageDraw.Draw(im)
    title=re.sub(r'\s*\(Free\)','',fm['title'])
    d.text((70,64),'CHESSDEPTH SHOP · PDF',font=b(24),fill=(224,231,255))
    tf=b(60) if len(title)<45 else b(50); y=112
    for ln in wrap(d,title,tf,800)[:4]: d.text((70,y),ln,font=tf,fill='white'); y+=int(tf.size*1.2)
    d.text((70,y+16),fm['level'][:70],font=r(26),fill=(224,231,255))
    price='Free download' if str(fm.get('price_inr'))=='0' else f"${fm['price_usd']} · Instant download"
    pw=d.textlength(price,font=b(28))
    d.rounded_rectangle([70,H-150,70+pw+44,H-92],radius=29,fill=(22,163,74) if 'Free' in price else (255,255,255))
    d.text((92,H-143),price,font=b(28),fill='white' if 'Free' in price else c1)
    d.text((70,H-70),'chessdepth.in/shop',font=b(24),fill='white')
    im.convert('RGB').save(f'assets/images/shop/{slug}.jpg',quality=86)
    s=open(f).read()
    if '\nimage:' not in s.split('---')[1]:
        s=s.replace('\ncategory:',f'\nimage: "/assets/images/shop/{slug}.jpg"\ncategory:',1); open(f,'w').write(s)
print('done')
