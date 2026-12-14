"""검토 페이지(아티팩트) 폴더 만들기.
사용: python3 build_page.py 작업폴더 plan.json 최종.mp4 잘린부분.mp4 원본.mp4 "제목" 버전번호 "한 줄 설명"
결과: 작업폴더/page/ (index.html, reel.mp4, cuts.mp4, tNN.jpg, cNN.jpg) → publish_files로 올리고 db 선언:
  declare_capabilities {"db":{"rules":[{"path":"","read":"admin","write":"admin"}]}}
피드백은 db 문서 feedback/v<버전>에 {text,data,at}로 저장됨 → db_get으로 읽기."""
import sys,os,json,subprocess
wd,plan,final,cuts,src,title,ver,sub=sys.argv[1:9]
pg=f"{wd}/page";os.makedirs(pg,exist_ok=True)
enc=lambda i,o:subprocess.run(["ffmpeg","-v","error","-y","-i",i,"-vf","scale=540:-2","-c:v","libx264","-crf","27","-c:a","aac","-b:a","96k","-movflags","+faststart",o],check=True)
enc(final,f"{pg}/reel.mp4");enc(cuts,f"{pg}/cuts.mp4")
shot=lambda i,t,o:subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",i,"-frames:v","1","-vf","scale=150:-2","-q:v","5",o],check=True)
P=json.load(open(plan));K=[];C=[];t=0
for i,(s,e,x) in enumerate(P["keep"],1):
    shot(f"{pg}/reel.mp4",t+min(0.4,(e-s)/2),f"{pg}/t{i:02d}.jpg")
    K.append({"n":i,"a":round(t,2),"b":round(t+e-s,2),"os":s,"oe":e,"text":x.strip(),"img":f"t{i:02d}.jpg"});t+=e-s
t=0
for i,c in enumerate([c for c in P["cuts"] if c["text"]],1):
    d=c["end"]-c["start"]+0.2;shot(src,c["start"],f"{pg}/c{i:02d}.jpg")
    C.append({"n":i,"a":round(t,2),"b":round(t+d,2),"os":c["start"],"oe":c["end"],"text":c["text"],"why":c["why"],"img":f"c{i:02d}.jpg"});t+=d
data=json.dumps({"keep":K,"cuts":C},ensure_ascii=False).replace("<","\\u003c")
h=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"review_page_template.html")).read()
h=h.replace("__DATA__",data).replace("__TITLE__",title).replace("__VER__",ver).replace("__SUB__",sub).replace("__KEY__",f"reel-{title}-v{ver}")
open(f"{pg}/index.html","w").write(h);print("ok",pg,len(K),"keep",len(C),"cuts")
