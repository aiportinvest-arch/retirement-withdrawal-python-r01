"""4장 (b): 실제 월 자료로 달러 30년 구간을 다시 계산해 결과 파일과 맞춘다."""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없으면 ch04/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np
import engine as E

saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch04" / "results.json").read_text(encoding="utf-8"))
usd = E.load_samples()["usd"]
net = usd[E.BLOCKS].to_numpy() - np.array([0.001, 0.001, 0.001, 0.0]) / 12
year_of = np.array(usd.index.year)
table = {}                                            # 해 -> (네 블록의 연 총수익, 연 물가배수)
for y in sorted(set(year_of.tolist())):
    pick = year_of == y
    if pick.sum() == 12:                              # 열두 달이 다 있는 해만
        table[y] = ((1 + net[pick]).prod(axis=0), float((1 + usd["CPI"].to_numpy()[pick]).prod()))


def lasts(start, weights, rate):
    money, old = 1.0, None
    for y in range(start, start + 30):
        blocks, cpi = table[y]
        if money < rate - 1e-12:
            return False
        money -= rate
        total = float(blocks @ weights)
        fee = 0.0 if old is None else E.COST * float(np.abs(weights - old).sum())
        money *= total * (1 - fee) / cpi
        old = blocks * weights / total
    return True


def edge(start, weights):
    low, high = 0.0, 0.20
    while high - low > 1e-5:
        mid = (low + high) / 2
        low, high = (mid, high) if lasts(start, weights, mid) else (low, mid)
    return low


print("표본 첫 달", usd.index[0].strftime("%Y-%m"), " 끝 달", usd.index[-1].strftime("%Y-%m"), " 온전한 해", min(table), "~", max(table))
starts = [y for y in table if y + 29 <= max(table)]
print("30년 구간", len(starts), "개:", starts[0], "~", starts[-1])
print("겹치지 않는 30년 구간", (len(starts) + 29) // 30, "개")
for rung in ("M2", "M3", "M5"):
    w = np.array(E.LADDER[rung])
    mine = {y: edge(y, w) for y in starts}
    theirs = {r["start"]: r["safemax"] for r in saved["usd_history_30y"][rung + "|W2"]["windows"]}
    gap = max(abs(mine[y] - theirs[y]) for y in starts)
    worst = min(mine, key=mine.get)
    broke = sum(not lasts(y, w, 0.04) for y in starts)
    print(f"{rung}: 최소 {mine[worst]:.2%}({worst}년 은퇴)  가운데 {np.median(list(mine.values())):.2%}  "
          f"4% 고갈 {broke}/{len(starts)}={broke / len(starts):.1%}  저장값과 최대 차이 {gap:.1e}")

w = np.array(E.LADDER["M3"])
low5 = sorted((edge(y, w), y) for y in starts)[:5]
print("M3 가장 나빴던 다섯 은퇴 해:", ", ".join(f"{y} {v:.2%}" for v, y in low5))
y0 = low5[0][1]
print(f"{y0}년 은퇴 첫 여섯 해 (실질 총배수, M3):",
      " ".join(f"{float(table[y][0] @ w) / table[y][1]:.3f}" for y in range(y0, y0 + 6)))
