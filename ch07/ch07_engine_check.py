# 실제 엔진으로 7장의 칸을 다시 돌려 결과 파일과 맞춘다.
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch07/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np  # noqa: E402
import engine as E  # noqa: E402

saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch07" / "results.json").read_text(encoding="utf-8"))["cells"]
data, lt = E.load_samples(), E.life_tables()
S = E.survival_mort(lt, "u", 65)
af = np.array([E.annuity_factor(S, t) for t in range(len(S))])

print("자료 기준월:", data["data_asof"])
for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    p = E.make_paths(data[smp], E.N_PATHS, E.PRE_YEARS + E.MAX_AGE - 55 + 1, seed, keep_month=False)
    print(f"[{smp}] 물가 연동 고정 4%: 배분 / 유지 확률(다시) / 유지 확률(파일) / 고갈(다시)")
    worst = 0.0
    for alloc in ("M1", "M2", "M3", "M4", "M5", "G3post"):
        res = E.draw(p, 65, alloc, "W2", 0.04, S, a_fac=af)
        k = E.kpis(res, S, 65, market_window=E.market_window_return(p))
        ref = saved[f"{smp}|{alloc}|W2|0.040"]
        worst = max(worst, abs(k["p_min"]["0.75target"] - ref["p_min"]["0.75target"]),
                    abs(k["ce"]["3.12"] - ref["ce"]["3.12"]))
        print(f"  {alloc:7s}{k['p_min']['0.75target']:8.4f}{ref['p_min']['0.75target']:8.4f}{k['p_depleted_surv']:8.4f}")
    print(f"  파일과의 가장 큰 차이(유지 확률·위험조정 인출): {worst:.2e}")
