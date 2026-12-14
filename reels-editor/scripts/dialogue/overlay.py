from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
import os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","fonts")+"/"
fPOV=ImageFont.truetype(F+"NotoSansKR900.ttf",60)
fME=ImageFont.truetype(F+"NanumGothicExtraBold.ttf",60)
fCO=ImageFont.truetype(F+"NanumMyeongjoEB.ttf",60)
fLAB=ImageFont.truetype(F+"NanumMyeongjoEB.ttf",86)
fEND=ImageFont.truetype(F+"NanumMyeongjoEB.ttf",70)
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def emoji(ch,size):
    im=Image.new("RGBA",(160,160),(0,0,0,0));ImageDraw.Draw(im).text((10,10),ch,font=EMO,embedded_color=True)
    im=im.crop(im.getbbox());return im.resize((size,int(size*im.height/im.width)),Image.LANCZOS)
def shadow_text(base,xy,txt,font,anchor="ma",spacing=14,blur=7,alpha=200):
    sh=Image.new("RGBA",base.size,(0,0,0,0));d=ImageDraw.Draw(sh)
    d.multiline_text((xy[0]+2,xy[1]+4),txt,font=font,fill=(0,0,0,alpha),anchor=anchor,align="center",spacing=spacing)
    sh=sh.filter(ImageFilter.GaussianBlur(blur));base.alpha_composite(sh)
    d=ImageDraw.Draw(base);d.multiline_text(xy,txt,font=font,fill="white",anchor=anchor,align="center",spacing=spacing,stroke_width=1,stroke_fill=(40,40,40))
def pov(base,txt):
    d=ImageDraw.Draw(base);e=emoji("😅",66)
    b=d.textbbox((0,0),txt,font=fPOV);tw=b[2]-b[0]+14+e.width;th=b[3]-b[1]
    x0=(W-tw)//2;y0=150
    d.rounded_rectangle((x0-30,y0-22,x0+tw+30,y0+th+30),14,fill="white")
    d.text((x0-b[0],y0-b[1]),txt,font=fPOV,fill="black")
    base.alpha_composite(e,(x0+tw-e.width,y0+(th-e.height)//2+2))
def label(base,y):
    # ✨코치✨ with fake italic
    t=Image.new("RGBA",(700,160),(0,0,0,0));d=ImageDraw.Draw(t);d.text((350,80),"코치",font=fLAB,fill="white",anchor="mm")
    t=t.transform(t.size,Image.AFFINE,(1,0.22,-18,0,1,0),Image.BICUBIC)
    sh=t.copy();sh.putalpha(t.getchannel("A").point(lambda a:a*0.7));sh=Image.merge("RGBA",(*[Image.new("L",t.size,0)]*3,sh.getchannel("A"))).filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(sh,(W//2-350+2,y-80+4));base.alpha_composite(t,(W//2-350,y-80))
    s=emoji("✨",58);bb=t.getbbox();
    base.alpha_composite(s,(W//2-350+bb[0]-s.width-8,y-s.height//2-6));base.alpha_composite(s,(W//2-350+bb[2]+8,y-s.height//2-6))
def frame(povtxt,cap,coach,out):
    im=Image.new("RGBA",(W,H),(0,0,0,0));pov(im,povtxt)
    cap="\n".join(wrap(l,fCO if coach else fME) for l in cap.split("|"))
    if coach: label(im,1130);shadow_text(im,(W//2,1195),cap,fCO)
    else: shadow_text(im,(W//2,1180),cap,fME)
    im.save(out)
def ending(povtxt,txt,out):
    im=Image.new("RGBA",(W,H),(0,0,0,150));pov(im,povtxt)
    shadow_text(im,(W//2,H//2),txt,fEND,anchor="mm",spacing=30);im.save(out)

def wrap(line,font,maxw=880):
    d=ImageDraw.Draw(Image.new("L",(1,1)))
    if d.textlength(line,font=font)<=maxw: return line
    w=line.split(" ");best=None
    for i in range(1,len(w)):
        a=" ".join(w[:i]);b=" ".join(w[i:]);m=max(d.textlength(a,font=font),d.textlength(b,font=font))
        if best is None or m<best[0]: best=(m,a+"\n"+b)
    return best[1] if best else line
