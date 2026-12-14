"""얼굴 위치 찾기 (opencv-python-headless<5, Haar). 사용: python3 face_top.py 원본.mp4
얼굴 박스 y의 최소/중앙값과 대략적인 머리 윗선(박스 top - 0.3*h)을 출력."""
import sys,cv2,subprocess,tempfile,glob,numpy as np
d=tempfile.mkdtemp();subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","fps=2",f"{d}/s_%04d.jpg"],check=True)
c=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml");R=[]
for f in sorted(glob.glob(f"{d}/*.jpg")):
    g=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2GRAY);H=g.shape[0]
    fs=c.detectMultiScale(g,1.1,6,minSize=(H//8,H//8))
    if len(fs):R.append(max(fs,key=lambda r:r[2]*r[3]))
R=np.array(R);top=R[:,1]-0.3*R[:,3]
print("frame",g.shape,"faces",len(R),"box_y min/median",R[:,1].min(),np.median(R[:,1]),"head_top min/median",int(top.min()),int(np.median(top)))
