"""완성된 릴스에 배경 음악을 깔고, 말할 때는 음악을 살짝 낮춤(사이드체인 덕킹).
사용: python3 add_bgm.py 입력.mp4 음악.wav 출력.mp4 [음악볼륨dB=-20] [엔딩시작초]
엔딩시작초를 주면 엔딩 동안 음악을 6dB 올렸다가 끝에서 페이드아웃."""
import sys,subprocess,json
i,m,o=sys.argv[1:4];vol=float(sys.argv[4]) if len(sys.argv)>4 else -20;end=float(sys.argv[5]) if len(sys.argv)>5 else None
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",i],capture_output=True,text=True).stdout)
up=f",volume='if(gte(t,{end}),{10**(6/20):.3f},1)':eval=frame" if end else ""
fc=(f"[1:a]aloop=-1:size=2e9,atrim=0:{dur:.3f},volume={vol}dB{up},afade=t=out:st={dur-1.5:.3f}:d=1.5,aformat=channel_layouts=stereo[m];"
    f"[0:a]asplit[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[md];"
    f"[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",i,"-i",m,"-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",o],check=True);print("ok",o)
