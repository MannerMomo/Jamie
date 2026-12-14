import json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
# 사용: python3 render.py final|numbered|cuts 출력.mp4 원본.mp4 plan.json caption.png
# final: 남긴 구간 + 자막 / numbered: 화면 아래 구간 번호 / cuts: 잘린 말만 모음
# 구간마다 따로 인코딩 후 이어붙임 (한 번에 trim하면 메모리 부족)
mode,out,SRC,PLAN,CAP=sys.argv[1:6]
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","fonts","NanumGothicExtraBold.ttf")
P=json.load(open(PLAN))
if mode=="cuts": segs=[(c["start"]-0.1,c["end"]+0.1,c["why"]) for c in P["cuts"] if c["text"]]
else: segs=[(k[0],k[1],k[2]) for k in P["keep"]]
fnt=ImageFont.truetype(FONT,50)
os.makedirs("parts",exist_ok=True); lst=[]
for i,(s,e,t) in enumerate(segs,1):
    d=e-s; ins=["-ss",f"{max(0,s-2):.3f}","-i",SRC]; off=s-max(0,s-2)
    vf=f"[0:v]trim={off:.3f}:{off+d:.3f},setpts=PTS-STARTPTS,fps=30"
    af=f"[0:a]atrim={off:.3f}:{off+d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d-0.015:.3f}:d=0.015[a]"
    if mode!="cuts": ins+=["-i",CAP]; vf+="[c];[c][1:v]overlay=0:0"
    if mode in("numbered","cuts"):
        im=Image.new("RGBA",(1080,1920),(0,0,0,0));dr=ImageDraw.Draw(im)
        lab=f"{'#' if mode=='numbered' else '잘린 #'}{i}   원본 {s:.1f}~{e:.1f}초"
        dr.rounded_rectangle((40,1690,1040,1790),20,fill=(0,0,0,180))
        dr.text((540,1740),lab,font=fnt,fill=(255,230,0),anchor="mm")
        im.save(f"parts/lab.png");n=len(ins)//2 if False else (2 if mode=="cuts" else 3)
        ins+=["-loop","1","-i","parts/lab.png"]; vf+=f"[d];[d][{1 if mode=='cuts' else 2}:v]overlay=0:0:shortest=1"
    if mode!="final": vf+=",scale=720:-2"
    vf+="[v]"
    p=f"parts/{mode}_{i:02d}.mp4"
    subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",vf+";"+af,"-map","[v]","-map","[a]","-t",f"{d:.3f}","-c:v","libx264","-preset","medium","-crf","17" if mode=="final" else "24","-pix_fmt","yuv420p","-c:a","pcm_s16le",p.replace(".mp4",".mov")],check=True)
    lst.append(p.replace(".mp4",".mov"))
open("parts/list.txt","w").write("".join(f"file '{os.path.basename(x)}'\n" for x in lst))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","parts/list.txt","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out],check=True)
