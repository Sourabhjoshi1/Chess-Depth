from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
INK=(31,37,71); BRASS=(176,138,78); W=(255,255,255)
G="/root/.fonts/EBGaramond.ttf"; P="/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"; PR="/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf"
covers=[Image.open(f).convert("RGB") for f in sorted(glob.glob("img/JTC-*-01.png"), reverse=True)]
def shadowed(im, h, angle):
    im=im.resize((int(im.size[0]*h/im.size[1]), h), Image.LANCZOS)
    pad=40; base=Image.new("RGBA",(im.size[0]+2*pad, im.size[1]+2*pad),(0,0,0,0))
    sh=Image.new("RGBA",base.size,(0,0,0,0)); d=ImageDraw.Draw(sh); d.rectangle([pad+8,pad+12,pad+im.size[0]+8,pad+im.size[1]+12],fill=(0,0,0,150))
    sh=sh.filter(ImageFilter.GaussianBlur(14)); base.alpha_composite(sh)
    # thin light edge so navy covers separate from each other
    fr=Image.new("RGBA",(im.size[0]+2,im.size[1]+2),(200,190,170,255)); base.alpha_composite(fr,(pad-1,pad-1))
    base.paste(im,(pad,pad))
    return base.rotate(angle, resample=Image.BICUBIC, expand=True)
def fan(canvas, cx, cy, h, spread=9, step=None):
    n=len(covers); step=step or int(h*0.16)
    for i,c in enumerate(covers):
        a=(n//2-i)*spread*0.5
        s=shadowed(c,h,a)
        x=cx+(i-n//2)*step-s.size[0]//2; y=cy-s.size[1]//2+abs(i-n//2)*10
        canvas.alpha_composite(s,(x,y))
def text(d,xy,t,font,size,fill):
    d.text(xy,t,font=ImageFont.truetype(font,size),fill=fill)
def wide(wd,ht,name,scale=1.0):
    c=Image.new("RGBA",(wd,ht),INK+(255,)); d=ImageDraw.Draw(c)
    # subtle board pattern
    sq=int(48*scale)
    for r in range(ht//sq+1):
        for k in range(wd//sq+1):
            if (r+k)%2==0 and k*sq>wd*0.45: d.rectangle([k*sq,r*sq,k*sq+sq,r*sq+sq],fill=(36,43,80))
    x=int(70*scale)
    d.rectangle([x,int(110*scale),x+int(60*scale),int(114*scale)],fill=BRASS)
    text(d,(x,int(130*scale)),"CHESSDEPTH ACADEMY  ·  5-BOOK PDF BUNDLE",P,int(17*scale),BRASS)
    text(d,(x,int(165*scale)),"Junior Tournament",G,int(66*scale),W)
    text(d,(x,int(238*scale)),"Chess",G,int(66*scale),W)
    text(d,(x,int(330*scale)),"The 12-week course for young",G,int(29*scale),(225,220,210))
    text(d,(x,int(366*scale)),"tournament players, rated 800 to 1500",G,int(29*scale),(225,220,210))
    items=["Course Book  ·  12 weekly chapters","Puzzle Workbook  ·  360 puzzles","Tournament Handbook","Test Papers  ·  4 tests","Parent Guide and Tracker"]
    y=int(430*scale)
    for it in items:
        d.rectangle([x,y+int(9*scale),x+int(9*scale),y+int(18*scale)],fill=BRASS)
        text(d,(x+int(22*scale),y),it,PR,int(18*scale),W); y+=int(32*scale)
    fan(c,int(wd*0.73),int(ht*0.5),int(ht*0.62))
    c.convert("RGB").save(name,quality=92)
wide(1280,720,"img/jtc-cover-1280x720.jpg")
wide(1200,630,"img/jtc-shop-1200x630.jpg",scale=0.9)
# square thumbnail
c=Image.new("RGBA",(600,600),INK+(255,)); d=ImageDraw.Draw(c)
fan(c,300,330,330,step=50)
text(d,(30,24),"Junior Tournament Chess",G,40,W); text(d,(32,76),"5-BOOK BUNDLE  ·  AGES 7 TO 16",P,15,BRASS)
c.convert("RGB").save("img/jtc-thumb-600.jpg",quality=92)
# interior preview strip
pages=[Image.open(f).convert("RGB") for f in [sorted(glob.glob("img/in1-*.png"))[0],sorted(glob.glob("img/in2-*.png"))[0],sorted(glob.glob("img/in3-*.png"))[0],sorted(glob.glob("img/in5-*.png"))[0]]]
c=Image.new("RGBA",(1280,720),(244,236,221,255)); d=ImageDraw.Draw(c)
h=560; x=40
for p in pages:
    s=shadowed(p,h,0); c.alpha_composite(s,(x-40,110-40)); x+=s.size[0]-60
text(d,(40,30),"Inside the bundle",G,44,INK)
text(d,(1240-560,48),"Lessons  ·  Daily puzzles  ·  Tournament rules  ·  Certificate",PR,17,(90,90,110))
c.convert("RGB").save("img/jtc-inside-1280x720.jpg",quality=92)
print("ok")
