import sherpa_onnx,soundfile as sf,json,sys
d="models/sherpa-onnx-whisper-medium/"
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+"medium-encoder.int8.onnx",decoder=d+"medium-decoder.int8.onnx",tokens=d+"medium-tokens.txt",language="ko",task="transcribe",num_threads=4,tail_paddings=800)
for w in sys.argv[1:]:
    a,sr=sf.read(w,dtype="float32"); out=[]
    for s,e in json.load(open(w+".chunks.json")):
        st=rec.create_stream(); st.accept_waveform(sr,a[int(max(0,s-0.1)*sr):int((e+0.1)*sr)])
        rec.decode_stream(st); t=st.result.text.strip(); out.append([s,e,t]); print(f"{w[2:8]} {s:6.2f}-{e:6.2f} {t}",flush=True)
    json.dump(out,open(w+".asr.json","w"),ensure_ascii=False)
