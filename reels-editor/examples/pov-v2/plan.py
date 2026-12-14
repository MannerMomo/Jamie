import json
ch=json.load(open("asr_chunks.json"))
# text fixes from longer-context pass
fix={0.26:"엄마들",42.37:"",13.79:"금고에 돈이 새어 나가면 잠을 이루지 못한다.",17.36:"그런데 시간은 매일 새어 나가는데",22.3:"시간에는 곳간이 없기 때문이다.",9.97:"곳간에 곡식이 줄면 우리는 즉시 알아차린다.",40.61:"우리 항상 손에는 핸드폰이 있지",52.61:"아이가 원하는 놀이",65.42:"아이랑 뭐 하고 싶어?",67.69:"아래 댓글로 남겨줘",43.19:"그리고 머릿속엔 다른 일 생각하고 있고"}
drop={51.04:"말 다시 시작 (\"아이가 원하는 거,\" → 바로 뒤에 다시 말함)",57.44:"말 끊김 (\"자기들은\" 하다 멈춤)",58.66:"말 끊김 (\"내일\" 하다 멈춤, 뒤에 3.5초 쉼)",66.33:"잡음"}
PRE,POST=0.08,0.14
keep=[];cuts=[]
for s,e,t in ch:
    t=fix.get(s,t)
    if s in drop: cuts.append({"start":s,"end":e,"text":t,"why":drop[s]}); continue
    keep.append([max(0,s-PRE),e+POST,t])
keep[-1][1]=min(70.7,keep[-1][1]+0.45)  # 마지막 미소 조금 남김
# merge overlapping/very close
m=[]
for s,e,t in keep:
    if m and s-m[-1][1]<0.12: m[-1][1]=e; m[-1][2]+=" "+t
    else: m.append([round(s,2),round(e,2),t])
json.dump({"keep":m,"cuts":cuts},open("plan.json","w"),ensure_ascii=False,indent=1)
tot=sum(e-s for s,e,_ in m)
for i,(s,e,t) in enumerate(m,1): print(i,s,e,round(e-s,2),t)
print("total",round(tot,2))
