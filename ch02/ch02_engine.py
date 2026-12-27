"""2장: 실제 자료로 에피소드 지수와 '나쁜 순서 10%' 를 다시 만든다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch02/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "book4"
sys.path.insert(0, str(ROOT / "experiments"))
import numpy as np
import pandas as pd
import engine as E
import lifecycle as L

data, lt = E.load_samples(), E.life_tables()


def saved(name):
    f = ROOT / "results" / "ko" / "ch02" / name
    return json.loads(f.read_text(encoding="utf-8"))["cells"]


def index_path(smp, retire, path):
    """1로 시작해 달마다 굴린 실질 가치. 첫 달과 1월에 비중을 맞춘다."""
    r = pd.Timestamp(retire) + pd.offsets.MonthEnd(0)
    five, ten = pd.DateOffset(years=5), pd.DateOffset(years=10)
    me = pd.offsets.MonthEnd(0)
    win = data[smp].loc[r - ten + me: r + five + me]
    value, hold, out = 1.0, None, []
    for stamp, row in win.iterrows():
        if hold is None or stamp.month == 1:
            gap = (r.year - stamp.year) * 12 + r.month - stamp.month
            w = (L.pre_weights(path, int(np.ceil(gap / 12))) if gap > 0
                 else L.post_weights(path, -gap // 12))
            hold = value * w
        rate = row[E.BLOCKS].to_numpy(float) - E.FEE / 12
        hold = hold * (1 + rate) / (1 + row["CPI"])
        value = float(hold.sum())
        out.append(value)
    return win.index, np.array(out)


ep = saved("episodes.json")
print("은퇴 달      경로  낙폭    고점 -> 저점        파일과 차이")
for smp, when in (("krw", "2007-11"), ("usd", "2000-08"), ("usd", "2007-10")):
    for path in ("G0", "G2", "G1"):
        months, v = index_path(smp, when, path)
        dd = v / np.maximum.accumulate(v)
        low = int(np.argmin(dd))
        top = int(np.argmax(v[:low + 1]))
        gap = np.max(np.abs(v - ep[f"{smp}|{when}|{path}"]["wealth_path"]))
        print(f"{smp} {when} {path}  {dd[low] - 1:6.1%}  "
              f"{months[top]:%Y-%m} -> {months[low]:%Y-%m}  {gap:.0e}")

cells = saved("results.json")
S = E.survival_mort(lt, "u", 65)
for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    paths = E.make_paths(data[smp], E.N_PATHS, 66, seed, keep_month=False)
    window = E.market_window_return(paths)
    print(f"[{smp}] 누적 배수 하위10% 문턱 {np.percentile(window, 10):.2f}"
          f", 가운데 {np.median(window):.2f}")
    for path, post in (("G0", "M5"), ("G2", "M2"), ("G3", "G3post")):
        for rule in ("W2", "W4a"):
            res = E.draw(paths, 65, post, rule, 0.04, S)
            k = E.kpis(res, S, 65, market_window=window)
            got = (k["p_short"]["0.75target"],
                   k["seq_risk"]["p_short_0.75target"])
            cell = cells[f"{smp}|{path}"]["rules"][rule]
            diff = max(abs(got[0] - cell["all"]["p_short"]),
                       abs(got[1] - cell["subset"]["p_short"]))
            print(f" {path} {rule:<3} 전체 {got[0]:5.1%}"
                  f"  하위10% {got[1]:5.1%}  차이 {diff:.0e}")
