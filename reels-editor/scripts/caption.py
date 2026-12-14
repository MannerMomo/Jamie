"""POV 자막 PNG 만들기 (1080x1920 투명). 기본: 주아체 100px, 흰 글씨+검은 테두리, 두 줄, 머리 위 중앙(y=245).
사용: python3 caption.py "POV: 첫줄\n둘째줄" 출력.png [y중심] [크기] [폰트경로]
얼굴 위치 확인: face_top.py로 머리 윗선 y를 구해서, 자막 아랫선이 그보다 위에 오게 y를 정함."""
import sys
from PIL import Image,ImageDraw,ImageFont
txt=sys.argv[1].replace("\\n","\n");out=sys.argv[2]
y=int(sys.argv[3]) if len(sys.argv)>3 else 245;size=int(sys.argv[4]) if len(sys.argv)>4 else 100
font=sys.argv[5] if len(sys.argv)>5 else __file__.rsplit("/",2)[0]+"/fonts/Jua.ttf"
im=Image.new("RGBA",(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
d.multiline_text((540,y),txt,font=ImageFont.truetype(font,size),fill="white",stroke_width=max(6,size//10),stroke_fill="black",anchor="mm",align="center",spacing=8)
im.save(out);print("bbox",im.getbbox())
