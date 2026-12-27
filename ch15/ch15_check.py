"""15장 (b) 본 실험과 사후 분석의 몇 칸을 실제 엔진으로 다시 계산한다. 저장하지 않는다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("AIPORT_ROOT 가 없으면 ch15/out/ 의 출력을 읽는다")
    sys.exit(2)
book = Path(root) / "book4"
sys.path.insert(0, str(book / "experiments"))
import numpy as np
import engine as E

res = book / "results" / "ko" / "ch15"
main = json.loads((res / "results.json").read_text(encoding="utf-8"))["cells"]
post = json.loads((res / "posthoc_equal_spending.json").read_text(encoding="utf-8"))["cells"]
data, lt = E.load_samples(), E.life_tables()
S = E.survival_mort(lt, "j", 65)
Y = E.MAX_AGE - 65 + 1
dth = S[:Y] - S[1:Y + 1]
CASES = (("M3", None, 1.0), ("M2", "M5", 0.7), ("M2", "M5", 0.5))
print("표본 구성        방식   부모유지  상속 가운데  저장값과 차이")
for smp, seed, k in (("krw", E.SEED, 0), ("usd", E.SEED + 1, 1)):
    p = E.make_paths(data[smp], E.N_PATHS, Y + 30, seed, keep_month=False)
    n = p.block_gross.shape[0]
    death = np.random.default_rng(20260926 + k).choice(Y, size=n, p=dth / dth.sum())
    for lv, nx, split in CASES:
        for label, table, w0 in (("본", main, 0.04), ("사후", post, 0.04 / split)):
            if nx is None and label == "사후":
                continue
            living = E.draw(p, 65, lv, "W2", w0, S, t0=0)
            left = living["W"][np.arange(n), death + 1] * split
            if nx:
                g = (p.block_gross[:, :Y] @ np.array(E.LADDER[nx])) / p.cpi_gross[:, :Y]
                grown = np.cumprod(g, axis=1)[np.arange(n), death]
                left = left + grown * (1 - split)
            parents = E.kpis(living, S, 65)["p_min"]["0.75target"]
            cell = table[f"{smp}|W2|{'purpose' if nx else 'single'}|{lv}|{nx}|{split}"]
            gap = max(abs(parents - cell["parents_p_min"]), abs(np.median(left) - cell["inherited_real"]["p50"]))
            name = f"{split:.0%} {lv}+{nx}" if nx else f"한 계좌 {lv}"
            print(f"{smp}  {name:11s} {label:4s} {parents:7.1%}   {np.median(left):7.2f}     {gap:.1e}")
