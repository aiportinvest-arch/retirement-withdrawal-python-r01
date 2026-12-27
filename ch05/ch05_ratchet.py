"""5장 (b'): 가드레일의 래칫(바닥)을 켜고 끄면 무엇이 달라지는지 같은 경로에서 본다. 진단일 뿐 채택하지 않는다."""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없으면 ch05/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np
import engine as E

lt, rows = E.life_tables(), E.load_samples()["usd"]
AGE, W0 = 65, 0.04
S = E.survival_mort(lt, "u", AGE)
Y = E.MAX_AGE - AGE + 1
af = np.array([E.annuity_factor(S, t) for t in range(Y + 1)])
p = E.make_paths(rows, E.N_PATHS, E.PRE_YEARS + Y, E.SEED + 1, keep_month=False)
w = np.array(E.LADDER["M3"])


def guard(step, ratchet):
    n = E.N_PATHS
    money, prev, top, old = np.ones(n), np.full(n, W0), np.full(n, W0), None
    paid = np.zeros((n, Y))
    broke = np.full(n, Y)                                   # 처음으로 다 못 꺼낸 해 (Y = 없음)
    for t in range(Y):
        if t == 0:
            want = np.full(n, W0)
        else:
            gauge = money / (prev * af[t]) * (W0 * af[0])
            want = prev * np.select([gauge < 0.8, gauge > 1.2], [1 - step, 1 + step], 1.0)
            if ratchet:
                want = np.maximum(want, (1 - step) * top)
        top = np.maximum(top, want)
        paid[:, t] = np.minimum(want, np.maximum(money, 0))
        broke = np.where((broke == Y) & (paid[:, t] < want - 1e-12), t, broke)
        money = money - paid[:, t]
        g = p.block_gross[:, E.PRE_YEARS + t, :]
        total = g @ w
        fee = 0.0 if old is None else E.COST * np.abs(w - old).sum(axis=1)
        money = money * total * (1 - fee) / p.cpi_gross[:, E.PRE_YEARS + t]
        old = g * w / total[:, None]
        prev = np.where(paid[:, t] > 0, want, prev)
    return paid, broke


def report(name, paid, broke):
    low = paid < 0.75 * W0 - 1e-12
    first = np.where(low.any(axis=1), low.argmax(axis=1), Y)
    alive_at = np.r_[S[:Y], 0.0]                            # 그해 초에 살아 있을 확률
    short = 1 - np.mean(1 - alive_at[first])
    dry = np.mean(alive_at[broke])
    life = (paid * S[:Y]).sum(axis=1) / S[:Y].sum()
    print(f"  {name:<16} 미달 {short:5.1%}  고갈 {dry:5.1%}  평생 인출 가운데값 {np.median(life):.2%}")


print("달러, 65세, 남녀 통합, M3, 시작 4%, 경로 10,000개")
for rule, step in (("W4a", 0.10), ("W4b", 0.20)):
    engine = E.draw(p, AGE, "M3", rule, W0, S, a_fac=af)["c"]
    mine, broke = guard(step, True)
    print(f"{rule}: 엔진과 재구현의 최대 차이 {np.abs(engine - mine).max():.1e}")
    report("래칫 켬(원래)", mine, broke)
    report("래칫 끔(진단)", *guard(step, False))
