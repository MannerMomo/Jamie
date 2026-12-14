"""1단계: 무음 구간으로 말 덩어리를 나누고 덩어리별로 받아쓰기.
사용: python3 transcribe.py 원본.mp4 작업폴더 [모델폴더]
모델: sherpa-onnx-whisper-medium (github.com/k2-fsa/sherpa-onnx releases, asr-models). HuggingFace가 막혀도 받을 수 있음.
결과: 작업폴더/audio.wav, chunks.json(무음/말 구간), asr_chunks.json([[시작,끝,텍스트],...])"""
import sys,os,re,json,subprocess
src,wd=sys.argv[1],sys.argv[2]; md=sys.argv[3] if len(sys.argv)>3 else "models/sherpa-onnx-whisper-medium"
os.makedirs(wd,exist_ok=True); wav=f"{wd}/audio.wav"
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-ac","1","-ar","16000",wav],check=True)
r=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=noise=-35dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
sil=list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)",r)],[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r)]))
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav],capture_output=True,text=True).stdout)
speech=[];t=0
for a,b in sil:
    if a>t+0.05: speech.append([round(t,2),round(a,2)])
    t=b
if t<dur-0.05: speech.append([round(t,2),round(dur,2)])
json.dump({"sil":sil,"speech":speech,"dur":dur},open(f"{wd}/chunks.json","w"))
import sherpa_onnx,soundfile as sf
p=lambda n:f"{md}/medium-{n}.int8.onnx"
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=p("encoder"),decoder=p("decoder"),tokens=f"{md}/medium-tokens.txt",language="ko",task="transcribe",num_threads=4,tail_paddings=800)
a,sr=sf.read(wav,dtype="float32");out=[]
for s,e in speech:
    st=rec.create_stream();st.accept_waveform(sr,a[int(max(0,s-0.08)*sr):int((e+0.08)*sr)]);rec.decode_stream(st)
    out.append([s,e,st.result.text.strip()]);print(f"{s:6.2f}-{e:6.2f} {out[-1][2]}",flush=True)
json.dump(out,open(f"{wd}/asr_chunks.json","w"),ensure_ascii=False)
