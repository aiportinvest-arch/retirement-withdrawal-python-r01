# 사이트가 읽는 레버 파일 전체를 훑어 칸마다 미달을 가장 많이 줄인 레버를 센다(계산이 아니라 집계).
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch10/out/ 의 출력을 읽는다")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "retirement_site" / "web" / "data" / "ko"
LEVERS = ["retire_delay_2", "retire_delay_5", "contrib_up", "rung_up", "rung_down"]
NAMES = {"retire_delay_2": "+2년", "retire_delay_5": "+5년", "contrib_up": "적립", "rung_up": "단 위",
         "rung_down": "단 아래", "none": "변화 없음"}

def cells():
    for f in sorted(DATA.glob("levers_*_t*.json")):
        _, sample, pol, ytr, hc, tgt = f.stem.split("_")
        for key, c in json.loads(f.read_text(encoding="utf-8"))["cells"].items():
            yield sample, pol, int(ytr), c

best, order, rows = {}, {}, 0
for sample, pol, ytr, c in cells():
    rows += 1
    d = {k: c["levers"][k]["delta"]["p_short"] for k in LEVERS if c["levers"].get(k)}
    top = min(d, key=d.get)
    top = top if d[top] < -1e-9 else "none"                  # 줄인 레버가 하나도 없으면 따로
    best.setdefault((sample, c["F_bucket"]), Counter())[top] += 1
    if "contrib_up" in d and abs(d["contrib_up"] - d["retire_delay_2"]) > 1e-9:
        order.setdefault((sample, ytr), Counter())[d["contrib_up"] < d["retire_delay_2"]] += 1

print(f"읽은 칸 {rows:,}개 (표본 2 × 정책 3 × 남은 해 8 × 소득 성격 3 × 목표 3 × 잔고·적립·연금)")
print("\n[1] 적립충분도 구간별 '미달을 가장 많이 줄인 레버'의 비율")
print("표본 F 구간    |  +5년 | 적립 |  +2년 | 단 위 | 없음")
for key in sorted(best, key=lambda k: (k[0], ["<0.6", "0.6-0.8", "0.8-1.0", "1.0-1.2", ">=1.2"].index(k[1]))):
    c = best[key]
    n = sum(c.values())
    print(f"{key[0]} {key[1]:8s} | " + " | ".join(
        f"{c[k] / n:5.1%}" for k in ("retire_delay_5", "contrib_up", "retire_delay_2", "rung_up", "none")))

print("\n[2] 적립 한 단계가 은퇴 +2년보다 컸던 칸의 비율(동률 제외)")
for sample in ("krw", "usd"):
    line = []
    for ytr in (0, 10, 20, 30, 35):
        c = order.get((sample, ytr), Counter())
        line.append(f"{ytr}년 {c[True] / max(sum(c.values()), 1):.0%}")
    print(f"  {sample}: " + ", ".join(line))

ci = json.loads((DATA.parents[3] / "book4" / "results" / "ko" / "ch10" / "ci.json").read_text(encoding="utf-8"))["cells"]
seen = Counter()
for key, v in ci.items():
    if v is None:
        continue
    sample, lever = key.split("|")[0], key.split("|")[-1]
    group = "위험 한 단" if lever.startswith("rung") else "은퇴 연기·적립"
    seen[(group, sample, "전체")] += 1
    seen[(group, sample, "구분")] += v["distinguishable"]
print("\n[3] 95% 구간이 0을 포함하지 않는 칸 (ci.json, 정책 3 × 상태 5)")
for group in ("은퇴 연기·적립", "위험 한 단"):
    print(f"  {group}: " + ", ".join(
        f"{s} {seen[(group, s, '구분')]}/{seen[(group, s, '전체')]}" for s in ("krw", "usd")))
