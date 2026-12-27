# 7장 결과 파일 180칸을 읽어 "어느 배분이 가장 높았나 / 낮았나"를 센다.
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch07/out/ 의 출력을 읽는다")
    sys.exit(2)
src = Path(os.environ["AIPORT_ROOT"]) / "book4" / "results" / "ko" / "ch07" / "results.json"
cells = json.loads(src.read_text(encoding="utf-8"))["cells"]
FIXED = ["M1", "M2", "M3", "M4", "M5"]
ALL = FIXED + ["G3post"]
RATES = ["0.030", "0.035", "0.040", "0.045", "0.050"]
print("칸 수:", len(cells))

def keep(s, a, r, w):
    return cells[f"{s}|{a}|{r}|{w}"]["p_min"]["0.75target"]

def bad(s, a, r, w):
    return cells[f"{s}|{a}|{r}|{w}"]["seq_risk"]["p_short_0.75target"]

best, worst = Counter(), Counter()
for s in ("krw", "usd"):
    for r in ("W2", "W3", "W4a"):
        for w in RATES:
            row = {a: keep(s, a, r, w) for a in FIXED}
            best[max(row, key=row.get)] += 1
            worst[min(row, key=row.get)] += 1
print("고정 다섯 배분 가운데 유지 확률 1위(30묶음):", dict(sorted(best.items())))
print("고정 다섯 배분 가운데 꼴찌(30묶음):", dict(sorted(worst.items())))
low = Counter()
for s in ("krw", "usd"):
    for r in ("W2", "W3", "W4a"):
        for w in RATES:
            row = {a: bad(s, a, r, w) for a in ALL}
            low[min(row, key=row.get)] += 1
print("나쁜 순서(하위 10%)에서 미달 확률이 가장 낮은 배분(30묶음):", dict(sorted(low.items())))
m5_worse = sum(bad(s, "M5", r, w) > min(bad(s, "M3", r, w), bad(s, "M4", r, w))
               for s in ("krw", "usd") for r in ("W2", "W3", "W4a") for w in RATES)
print("나쁜 순서에서 M5 가 M3·M4 중 나은 쪽보다 나쁜 묶음:", m5_worse, "/ 30")
