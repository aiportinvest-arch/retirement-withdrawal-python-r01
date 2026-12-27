"""16장 (b) 가정 대신 과거 표본을 다시 섞은 경로로 각 단의 손실을 잰다. 연구용 계산이며 저장하지 않는다."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("AIPORT_ROOT 가 없으면 ch16/out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "book4" / "experiments"))
import numpy as np
import engine as E

data, lt = E.load_samples(), E.life_tables()
S = E.survival_mort(lt, "j", 65)
print("[1] 실질 손익의 아래 꼬리 (1년·3년 누적, 10,000 경로, 하위 5% / 하위 1%)")
for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    p = E.make_paths(data[smp], E.N_PATHS, 46 + 30, seed, keep_month=False)
    print(f"  {smp}")
    for rung in ("R0", "M1", "M2", "M3", "M4", "M5"):
        g = (p.block_gross[:, :3] @ np.array(E.LADDER[rung])) / p.cpi_gross[:, :3]
        one, three = g[:, 0] - 1, g.prod(axis=1) - 1
        q = lambda x, a: np.percentile(x, a)
        print(f"    {rung}  1년 {q(one, 5):+6.1%} {q(one, 1):+6.1%}   3년 {q(three, 5):+6.1%} {q(three, 1):+6.1%}")

print("\n[2] 가정 가족: 부모 생활비 30억, 첫해 인출률(W2), 부부, 원화 표본")
p = E.make_paths(data["krw"], E.N_PATHS, 46 + 30, E.SEED, keep_month=False)
for rung in ("M2", "M3"):
    for w0 in (0.027, 0.035, 0.045):
        r = E.draw(p, 65, rung, "W2", w0, S, t0=0)
        k = E.kpis(r, S, 65)
        print(f"    {rung}  연 {w0 * 30:.2f}억  최소 생활 유지 {k['p_min']['0.75target']:6.1%}"
              f"  사망 시 잔고 가운데 {k['bequest']['p50'] * 30:5.1f}억")
