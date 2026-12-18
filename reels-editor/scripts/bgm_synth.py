"""잔잔한 피아노풍 배경 음악을 직접 합성 (저작권 걱정 없음).
사용: python3 bgm_synth.py 길이초 출력.wav [bpm=66]
코드 진행 Cmaj7 - Am7 - Fmaj7 - G(sus) 반복, 부드러운 아르페지오 + 낮은 패드."""
import sys,numpy as np,soundfile as sf
dur=float(sys.argv[1]);out=sys.argv[2];bpm=float(sys.argv[3]) if len(sys.argv)>3 else 66
sr=44100;n=int((dur+2)*sr);L=np.zeros(n);R=np.zeros(n)
f=lambda m:440*2**((m-69)/12)
CH=[[48,55,64,67,71],[45,52,60,64,67],[41,48,57,60,64],[43,50,59,62,67]]
beat=60/bpm;bar=4*beat
def note(t0,m,vel,length,pan):
    i0=int(t0*sr);m_=int(length*sr)
    if i0>=n: return
    m_=min(m_,n-i0);t=np.arange(m_)/sr;fr=f(m)
    env=np.exp(-t*(1.6+fr/900))*(1-np.exp(-t*180))
    w=(np.sin(2*np.pi*fr*t)+0.35*np.sin(4*np.pi*fr*t)*np.exp(-t*3)+0.12*np.sin(6*np.pi*fr*t)*np.exp(-t*5))*env*vel
    L[i0:i0+m_]+=w*(1-pan);R[i0:i0+m_]+=w*pan
def pad(t0,ms,length):
    i0=int(t0*sr);m_=min(int(length*sr),n-i0)
    if m_<=0: return
    t=np.arange(m_)/sr;env=np.minimum(1,t/1.2)*np.minimum(1,(length-t)/1.2)
    w=sum(np.sin(2*np.pi*f(m-12)*t)+0.5*np.sin(2*np.pi*f(m-12)*1.003*t) for m in ms[:3])*env*0.05
    L[i0:i0+m_]+=w;R[i0:i0+m_]+=w
rng=np.random.default_rng(7);t=0;k=0
pat=[0,2,3,4,3,2,1,2]
while t<dur+bar:
    c=CH[k%4];pad(t,c,bar+0.6)
    note(t,c[0]-12,0.30,bar,0.5)
    for j,p in enumerate(pat):
        note(t+j*beat/2+rng.uniform(0,0.015),c[p]+12*(p>=3 and k%8>=4),0.16*(1.1 if j==0 else 1)*rng.uniform(0.85,1.05),beat*3,0.3+0.4*(j%2))
    t+=bar;k+=1
# simple room reverb (feedback delays)
for d,g in [(0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2)]:
    s=int(d*sr);L[s:]+=g*R[:-s]*0.6;R[s:]+=g*L[:-s]*0.6
x=np.stack([L,R],1)[:int(dur*sr)];fade=int(2*sr);x[:int(1.5*sr)]*=np.linspace(0,1,int(1.5*sr))[:,None];x[-fade:]*=np.linspace(1,0,fade)[:,None]
x/=np.abs(x).max()*1.12;sf.write(out,x.astype(np.float32),sr);print("ok",out,dur)
