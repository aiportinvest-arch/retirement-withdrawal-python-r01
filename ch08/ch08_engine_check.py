# 8장 실험 함수를 그대로 불러 손계산·결과 파일과 맞춘다. 저장하는 main() 은 부르지 않는다.
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch08/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import ch08_public_pension as C8  # noqa: E402
import engine as E  # noqa: E402

saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch08" / "results.json").read_text(encoding="utf-8"))
data, lt = E.load_samples(), E.life_tables()
S60 = E.survival_mort(lt, "u", 60)

def my_pv(start, rate):
    total = 0.0
    for t in range(start - 60, len(S60)):
        total += C8.FACTOR[start] * float(S60[t]) * (1 + rate) ** -t
    return total

print("살아 있을 확률(60세 조건, 남녀 통합):",
      " ".join(f"{a}세 {S60[a - 60]:.3f}" for a in (76, 83, 90, 95, 100)))
print("현재가치 비율(실질 2%):  시작 / 손계산 / 함수 / 파일")
for st in (60, 62, 67, 70):
    print(f"  {st}세  {my_pv(st, 0.02) / my_pv(65, 0.02):.6f}  {C8.pv_ratio(S60, st, 0.02):.6f}"
          f"  {saved['pv_ratio']['base|u|0.02'][str(st)]:.6f}")
print("손익분기(할인 0/1/2%):",
      {f"{a}->{b}": [C8.breakeven(a, b, r) for r in (0.0, 0.01, 0.02)] for a, b in ((60, 65), (65, 70))})

# 브리지: 원화·달러, 연금 2%, 첫해 4%, M3
print("브리지(u, 연금 = 잔고의 2%, w0 4%, M3): 유지(전체) / 85세 고갈 / 95세 고갈")
worst = {"W2": 0.0, "W4a": 0.0}
for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    p = E.make_paths(data[smp], E.N_PATHS, E.PRE_YEARS + E.MAX_AGE - 60 + 1, seed, keep_month=False)
    for rule in ("W2", "W4a"):
        for start in (60, 65, 70):
            r = C8.bridge(p, lt, "u", 0.02, start, 0.04, rule, "M3")
            ref = saved["bridge"][f"{smp}|u|0.02|{start}|0.04|{rule}|M3"]
            worst[rule] = max(worst[rule], max(abs(r[k] - ref[k]) for k in r))
            print(f"  {smp} {rule:3s} {start}세  {r['p_min_total']:.4f}  {r['p_depleted_85']:.4f}  {r['p_depleted_95']:.4f}")
print("파일과의 가장 큰 차이(규칙별):", {k: f"{v:.1e}" for k, v in worst.items()})
print("60·64·69·70·71·80세의 필요 인출(70세 시작, 잔고 1 기준):",
      [round(max(0.06 - (C8.FACTOR[70] * 0.02 if 60 + t >= 70 else 0.0), 0.0), 4) for t in (0, 4, 9, 10, 11, 20)])
