"""3장: 실제 엔진의 인출 함수로 결과 파일을 다시 만든 뒤, 채우는 규칙만 바꾼 재구현과 견준다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch03/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "book4"
sys.path.insert(0, str(ROOT / "experiments"))
import numpy as np
import engine as E

data, lt = E.load_samples(), E.life_tables()
saved = json.loads((ROOT / "results" / "ko" / "ch03" / "results.json").read_text(encoding="utf-8"))["cells"]
S = E.survival_mort(lt, "u", 65)
after = np.append(S[:46], 0.0)                  # 65~110세: 46해
M2 = np.array(E.LADDER["M2"])


def rerun(p, years, mode):
    """mode: 'good'(좋은 해 뒤에만 채움), 'always'(해마다), 'never'(안 채움). 인출은 연 0.04 실질 고정."""
    n, c0 = p.block_gross.shape[0], 0.04
    a = np.full(n, 1 - years * c0)
    d = np.full(n, years * c0)
    ok, prev = np.ones(n, bool), None
    first_bad = np.full(n, 46)
    for t in range(46):
        paid = np.minimum(c0, a + d)
        first_bad = np.where((first_bad == 46) & (paid < 0.75 * c0 - 1e-12), t, first_bad)
        take = np.where(ok, np.minimum(paid, a), np.maximum(paid - d, 0)) if years else paid
        a, d = a - take, d - (paid - take)
        if years and mode != "never":
            fill = np.clip(years * c0 - d, 0, a) * (ok if mode == "good" else 1)
            a, d = a - fill, d + fill
        g = p.block_gross[:, E.PRE_YEARS + t, :] @ M2
        cost = 0 if prev is None else E.COST * np.abs(M2 - prev).sum(axis=1)
        a = a * g * (1 - cost) / p.cpi_gross[:, E.PRE_YEARS + t]
        d = d * p.block_gross[:, E.PRE_YEARS + t, 3] / p.cpi_gross[:, E.PRE_YEARS + t]
        prev = E.drifted(p, M2, E.PRE_YEARS + t)
        ok = g * (1 - cost) >= 1
    return float(np.mean(1 - after[first_bad]))


for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    p = E.make_paths(data[smp], E.N_PATHS, E.PRE_YEARS + E.MAX_AGE - 55 + 1, seed, keep_month=False)
    print(f"[{smp}] M2, 물가 연동 4%, 65세 은퇴")
    print("예금  판해  p_min(엔진)  p_min(파일)  재구현  늘채움  안채움")
    diff = 0.0
    for years in range(4):
        res = E.draw(p, 65, "M2", "W2", 0.04, S, buffer_years=years)
        sold = float(np.median((res["sold_after_fall"] * S[:46]).sum(axis=1)))
        got = E.kpis(res, S, 65)["p_min"]["0.75target"]
        cell = saved[f"{smp}|M2|W2|0.040|{years}"]
        diff = max(diff, abs(sold - cell["years_sold_after_fall_p50"]))
        alt = [rerun(p, years, mode) for mode in ("good", "always", "never")]
        print(f"{years}년 {sold:6.2f} {got:11.4f} {cell['p_min']['0.75target']:12.4f}"
              + "".join(f" {x:7.4f}" for x in alt))
    print(f"  판해 값과 결과 파일의 최대 차이 {diff:.2f}")
