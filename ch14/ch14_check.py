"""14장 (b) 실제 엔진으로 일부 칸을 다시 계산해 결과 파일과 맞춘다. 저장하지 않는다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("AIPORT_ROOT 가 없으면 ch14/out/ 의 출력을 읽는다")
    sys.exit(2)
book = Path(root) / "book4"
sys.path.insert(0, str(book / "experiments"))
import numpy as np
import engine as E
import ch14_15_family as F

saved = json.loads((book / "results" / "ko" / "ch14" / "results.json").read_text(encoding="utf-8"))["cells"]
data, lt = E.load_samples(), E.life_tables()
Y = E.MAX_AGE - 65 + 1


def my_prob(end, S, B):
    """bequest_prob 를 해 단위 누적 합으로 다시 쓴 것."""
    total = 0.0
    for t in range(Y):
        total += (S[t] - S[t + 1]) * float((end[:, t] >= B).mean())
    return total / float(S[0] - S[Y])


for smp, seed, mort in (("krw", E.SEED, "u"), ("usd", E.SEED + 1, "j")):
    p = E.make_paths(data[smp], E.N_PATHS, E.PRE_YEARS + Y, seed, keep_month=False)
    S = E.survival_mort(lt, mort, 65)
    print(f"[{smp} {mort} M3] 규칙 / 목표 0·25·50·100% 의 시작 인출률 / 저장값과 일치")
    for rule in ("W2", "W3", "W4a"):
        curve = {}
        for w0 in F.GRID:
            r = E.draw(p, 65, "M3", rule, float(w0), S)
            curve[float(w0)] = [F.bequest_prob(r, S, max(B / 100, 1e-4)) for B in F.BEQ]
            if w0 == 0.04:
                gap = abs(my_prob(r["W"][:, 1:Y + 1], S, 0.5) - curve[float(w0)][2])
        cal = {}
        for i, B in enumerate(F.BEQ):
            ok = [w0 for w0, v in curve.items() if v[i] >= 0.80]
            cal[str(B)] = max(ok) if ok else None
        same = cal == saved[f"{smp}|{mort}|{rule}|M3"]["calibrated_w0_by_bequest_pct"]
        txt = " ".join("  없음" if v is None else f"{v:6.2%}" for v in cal.values())
        print(f"  {rule:3s} {txt}   {same}   (재구현 차이 {gap:.1e})")
    r = E.draw(p, 65, "M3", "W2", 0.04, S)
    print("  W2 4% 에서 사망 시 잔고 가운데값(첫해 잔고의 배):",
          f"{E.wquantile(r['W'][:, 1:Y + 1], np.broadcast_to(S[:Y] - S[1:Y + 1], (E.N_PATHS, Y)), [50])[0]:.2f}")
