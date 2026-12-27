"""4장 (b'): 엔진의 30년 부트스트랩을 불러 저장값과 맞추고, 인출률과 기간을 바꿔 본다."""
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

saved = json.loads((ROOT / "book4/results/ko/ch04/results.json").read_text(encoding="utf-8"))["bootstrap_30y"]["usd"]
usd = E.load_samples()["usd"]


def dry(rung, w0, years):
    """years 년 동안 반드시 살아 있다고 두었을 때의 고갈 확률."""
    alive = np.r_[np.ones(years), 0.0]
    p = E.make_paths(usd, E.N_PATHS, E.PRE_YEARS + years, E.SEED + 1, keep_month=False)
    r = E.draw(p, E.MAX_AGE - years + 1, rung, "W2", w0, alive)
    return float(np.mean(r["d"] < years))


print(f"달러, 물가 연동, 경로 {E.N_PATHS:,}개   M3 4% 30년: {dry('M3', 0.04, 30):.4f} (저장값 {saved['M3|W2|0.040']['p_depleted_30y']:.4f})")
print("인출률 " + "".join(f"{r:>7}" for r in E.RUNGS))
for w0 in (0.030, 0.035, 0.040, 0.045, 0.050):
    print(f"{w0:5.1%}  " + "".join(f"{dry(r, w0, 30):7.1%}" for r in E.RUNGS))
print("M3 4%, 기간만 바꿈: " + "  ".join(f"{y}년 {dry('M3', 0.04, y):.1%}" for y in (20, 25, 30, 35)))
