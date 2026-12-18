# 사용법: python3 render_dialogue.py plan.json 나.mp4 코치.mp4 출력.mp4 [마지막줄_끝초]
import json,subprocess,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from overlay import frame,ending
P=json.load(open(sys.argv[1]));SRC={"A":sys.argv[2],"C":sys.argv[3]};OUT=sys.argv[4];LAST_END=float(sys.argv[5]) if len(sys.argv)>5 else None
os.makedirs("parts",exist_ok=True);lst=[];t=0;meta=[]
def clip(src,s,e,png,out,extra_v="",tail=0):
    d=e-s;pre=max(0,s-2);off=s-pre
    vf=f"[0:v]trim={off:.3f}:{off+d:.3f},setpts=PTS-STARTPTS,fps=30{extra_v}[b];[b][1:v]overlay=0:0,format=yuv420p[v]"
    af=f"[0:a]atrim={off:.3f}:{off+d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03{',apad' if tail else ''}[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{pre:.3f}","-i",SRC[src],"-i",png,"-filter_complex",vf+";"+af,"-map","[v]","-map","[a]","-t",f"{d+tail:.3f}","-c:v","libx264","-preset","medium","-crf","18","-c:a","pcm_s16le","-ar","48000","-ac","2",out],check=True)
for i,(sp,name,cl) in enumerate(P["segs"],1):
    a=t;texts=[]
    for j,(src,s,e,txt) in enumerate(cl):
        png=f"parts/o{i:02d}_{j}.png";parts=txt.split("|")
        # long two-part captions: split in time if both halves long
        if len(parts)==2 and len(txt)>24 and (e-s)>3.2 and not txt.startswith('"이거'):
            cut=s+(e-s)*len(parts[0])/(len(parts[0])+len(parts[1]))
            pieces=[(s,cut,parts[0]),(cut,e,parts[1])]
        else: pieces=[(s,e,txt)]
        for k,(ps,pe,pt) in enumerate(pieces):
            png=f"parts/o{i:02d}_{j}_{k}.png";frame(P["pov"],pt,sp=="C",png)
            out=f"parts/p{i:02d}_{j}_{k}.mov"
            last=(i==len(P["segs"]) and j==len(cl)-1 and k==len(pieces)-1)
            if last and LAST_END: pe=LAST_END
            clip(src,ps,pe,png,out);lst.append(out);t+=pe-ps
        texts.append(txt.replace("|"," "))
    meta.append({"n":i,"who":"나" if sp=="A" else "코치","name":name,"a":round(a,2),"b":round(t,2),"src":os.path.basename(SRC[sp]),"os":cl[0][1],"oe":cl[-1][2],"text":" / ".join(texts)})
# ending card over the last speaker's frames + freeze (last speaker may be 나 or 코치)
ending(P["pov"],P["ending"],"parts/end.png");END_SRC=SRC[cl[-1][0]]
subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{LAST_END or cl[-1][2]:.3f}","-i",END_SRC,"-i","parts/end.png","-filter_complex","[0:v]fps=30,tpad=stop_mode=clone:stop_duration=3[b];[b][1:v]overlay=0:0,fade=t=in:d=0.4:alpha=0,format=yuv420p[v];[0:a]afade=t=out:st=1.4:d=0.4,apad[a]","-map","[v]","-map","[a]","-t",str(P["ending_dur"]),"-c:v","libx264","-preset","medium","-crf","18","-c:a","pcm_s16le","-ar","48000","-ac","2","parts/pend.mov"],check=True)
lst.append("parts/pend.mov");meta.append({"n":len(meta)+1,"who":"엔딩","name":"엔딩 자막","a":round(t,2),"b":round(t+P["ending_dur"],2),"src":"","os":LAST_END or cl[-1][2],"oe":None,"text":P["ending"].replace("\n"," ")})
open("parts/list.txt","w").write("".join(f"file '{os.path.basename(x)}'\n" for x in lst))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","parts/list.txt","-c:v","copy","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",OUT],check=True)
json.dump(meta,open(os.path.splitext(OUT)[0]+".meta.json","w"),ensure_ascii=False,indent=1);print("done",t+P["ending_dur"])
