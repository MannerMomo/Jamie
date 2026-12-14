import re,subprocess,json,sys
w=sys.argv[1]; dur=float(sys.argv[2])
r=subprocess.run(["ffmpeg","-i",w,"-af","silencedetect=noise=-35dB:d=0.3","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r)];en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r)]
sp=[];t=0
for a,b in zip(st,en):
    if a>t+0.1: sp.append([round(t,2),round(a,2)])
    t=b
if t<dur-0.1: sp.append([round(t,2),dur])
json.dump(sp,open(w+".chunks.json","w")); print(len(sp)); print(sp)
