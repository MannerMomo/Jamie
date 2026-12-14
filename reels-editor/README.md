# 릴스 편집 포맷

말하는 영상(세로 9:16)을 릴스용으로 다듬고, 구간별 검토 페이지로 수정 지시를 받는 방식이에요.

## 기본 스타일
- 버벅임, 말 다시 시작, 끊긴 말, 긴 쉼은 자르고 문장 사이 쉼은 약 0.2초로 줄임 (구간 앞 0.08초, 뒤 0.14초 여유)
- 마지막 구간 끝은 0.45초 더 남겨 표정이 보이게 함
- POV 자막: 주아체(Jua) 100px, 흰 글씨 + 검은 테두리, 두 줄, 머리 바로 위 중앙
- 결과물: 최종 mp4, 구간번호 미리보기 mp4, 잘린부분 모음 mp4, 구간표.md, 검토 페이지

## 순서
1. `pip install sherpa-onnx soundfile pillow "opencv-python-headless<5"`, 모델은 `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-medium.tar.bz2`에서 int8 파일과 tokens만 풀기
2. `python3 scripts/transcribe.py 원본.mp4 work` → 말 덩어리별 받아쓰기
3. 받아쓰기를 읽고 `plan.json` 작성 (예시: `examples/pov-v2/plan.py`, `plan.json`)
   - `keep`: `[[원본시작, 원본끝, 대사], ...]`, `cuts`: `[{start,end,text,why}, ...]`
   - 의심 구간은 앞뒤를 넓게 다시 받아쓰기해서 진짜 버벅임인지 확인 (예: "지"가 "있지"의 끝일 수 있음)
4. `python3 scripts/face_top.py 원본.mp4` → 머리 윗선 확인, `python3 scripts/caption.py "POV: ...\n..." caption.png 245`
5. `python3 scripts/render.py final|numbered|cuts 출력.mp4 원본.mp4 plan.json caption.png`
6. `python3 scripts/build_page.py work plan.json 최종.mp4 잘린부분.mp4 원본.mp4 "제목" 1 "한 줄 설명"` → `work/page/`를 아티팩트로 올리고 db 선언
7. 사용자가 "피드백 보냈어"라고 하면 db 문서 `feedback/v<버전>`을 읽고 반영 → 버전 올려 다시 5~6단계
