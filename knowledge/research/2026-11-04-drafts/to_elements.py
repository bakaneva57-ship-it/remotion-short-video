"""Пробный перевод плана «как Ната» (b1-plan.json) в модель элементов v1 — проверка шага А3."""
import json, sys
from collections import Counter
plan = json.load(open(sys.argv[1]))
K = {"BODY_TOP":1180,"PAPER_TOP":250,"BLOCK_LEFT":70,"PLATE_STEP_X":48,"PLATE_H":66,"SAFE_RIGHT":960,"SINGLE_BOX":[230,560,620,1100],"WIDE_BOX":[90,720,900,506]}
els, auto_from_code = [], Counter()
def add(e): els.append(e)
add({"id":"base","type":"video","track":"video","s":0,"e":plan["end"],"src":plan["video"],"position":{"x":0,"y":0,"w":1080,"h":1920},"role":"talking_head","origin":"plan"})
if plan.get("title"):
    t=plan["title"]; add({"id":"title","type":"text","track":"element","s":t["from"],"e":t["to"],"text":t["text"],"role":"hook_title","position":{"x":60,"y":120,"w":960,"h":110},"origin":"code"}); auto_from_code["title.position"]+=1
for i,p in enumerate(plan["phrases"],1):
    top = p.get("top") or (K["PAPER_TOP"] if p["place"]=="paper" else K["BODY_TOP"])
    if "top" not in p: auto_from_code["phrase.top"]+=1
    g=f"ph-{i:02d}"
    add({"id":g,"type":"group","track":"caption","s":p["from"],"e":p["to"],"role":"phrase","layout":"ladder","position":{"x":K["BLOCK_LEFT"],"y":top},"origin":"plan" if "top" in p else "code"})
    for j,pl in enumerate(p["plates"]):
        add({"id":f"{g}-pl{j+1}","parent":g,"type":"text","track":"caption","s":pl["at"],"e":p["to"],"text":pl["text"],"role":"plate",
             "position":{"x":K["BLOCK_LEFT"]+j*K["PLATE_STEP_X"],"y":top+j*(K["PLATE_H"]+8)},"style":{"bg":"white" if pl.get("white") else "theme.main"},"origin":"code"})
        auto_from_code["plate.position"]+=1
    if p.get("accent"):
        add({"id":f"{g}-acc","parent":g,"type":"text","track":"caption","s":p["accent"]["at"],"e":p["to"],"text":" / ".join(p["accent"]["lines"]),"role":"accent","origin":"code"}); auto_from_code["accent.position"]+=1
for i,w in enumerate(plan["windows"],1):
    b=w["box"]; add({"id":f"win-{i:02d}","type":"image" if not w.get("src","").endswith(".mp4") else "video","track":"element","s":w["from"],"e":w["to"],"src":w.get("src"),
        "role":"window","position":{"x":b["left"],"y":b["top"],"w":b["width"],"h":b["height"]},"rotation":w.get("rotate",0),"frame":"phone" if w.get("phone") else "white","origin":"plan"})
for i,ins in enumerate(plan["inserts"],1):
    box=K["WIDE_BOX"] if any(it.get("wide") for it in ins["items"]) else K["SINGLE_BOX"]
    add({"id":f"ins-{i:02d}","type":"group","track":"scene","s":ins["from"],"e":ins["to"],"role":"insert","layout":ins["layout"],"bg":ins.get("bg","grid"),
         "position":dict(zip("xywh",box)),"items":len(ins["items"]),"origin":"code"}); auto_from_code["insert.position"]+=1
for i,pu in enumerate(plan["punches"],1):
    add({"id":f"punch-{i:02d}","type":"effect","track":"scene","s":pu["from"],"e":pu["to"],"role":"punch","scale":pu["scale"],"anchor":{"x":pu["x"],"y":pu["y"]},"origin":"plan"})
for i,sf in enumerate(plan.get("sfx",[]),1):
    add({"id":f"sfx-{i:02d}","type":"audio","track":"audio","s":sf["at"],"e":sf["at"]+1,"src":sf["src"],"volume":sf.get("volume",1),"role":"sfx","origin":"plan"})
c=Counter(e["role"] for e in els); o=Counter(e["origin"] for e in els)
print("элементов", len(els), dict(c)); print("откуда положение:", dict(o)); print("вычисляется в коде:", dict(auto_from_code))
json.dump(els[:1]+[e for e in els if e["id"] in ("title","ph-01","ph-01-pl1","win-03","ins-01","punch-01")], open(sys.argv[2],"w"), ensure_ascii=False, indent=1)
