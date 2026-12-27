# 실험의 run() 을 그대로 불러 결과 파일과 맞추고, 1,500만 원 선을 바꿔 본다. main() 은 부르지 않는다.
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch09/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np  # noqa: E402
import ch09_accounts as C9  # noqa: E402
import engine as E  # noqa: E402

saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch09" / "results.json").read_text(encoding="utf-8"))["cells"]
data, lt = E.load_samples(), E.life_tables()
S = E.survival_mort(lt, "u", 65)
af = np.array([E.annuity_factor(S, t) for t in range(len(S))])
p = E.make_paths(data["krw"], E.N_PATHS, E.PRE_YEARS + E.MAX_AGE - 65 + 1, E.SEED, keep_month=False)
MIX = C9.MIXES["balanced"]


def cell(order):
    return C9.run(p, S, 600_000_000, MIX, order, "W2", 0.05, af)


print("원화, 6억 원, 반반, W2, 퇴직세율 5%  (평생 세금 / 시작 총액)")
worst = 0.0
for o in C9.ORDERS:
    r = cell(o)
    ref = saved[f"krw|u|600000000|balanced|{o}|W2|0.05"]
    worst = max(worst, abs(r["tax_paid_real_life_p50"] - ref["tax_paid_real_life_p50"]))
    print(f"  {o}  다시 {r['tax_paid_real_life_p50']:.4%}  파일 {ref['tax_paid_real_life_p50']:.4%}"
          f"  유지 {r['p_min_after_tax']:.4%}")
print(f"파일과의 가장 큰 세금 차이: {worst:.1e}")
print()
print("모듈의 LINE 값만 바꿔 다시 계산(파일은 건드리지 않음)")
base_line = C9.LINE
for line in (12_000_000, 15_000_000, 20_000_000):
    C9.LINE = line
    print(f"  연 {line // 10000:,}만 원:", "  ".join(f"{o} {cell(o)['tax_paid_real_life_p50']:.3%}" for o in C9.ORDERS))
C9.LINE = base_line
