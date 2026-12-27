"""13장 (b) 실제 엔진 함수를 불러 결과 파일과 맞춘다. 저장은 안 한다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("AIPORT_ROOT 가 없으면 ch13/out/ 의 출력을 읽는다")
    sys.exit(2)
book = Path(root) / "book4"
sys.path.insert(0, str(book / "experiments"))
import numpy as np
import engine as E
import lifecycle as L
import ch13_operations as C13

f = book / "results" / "ko" / "ch13" / "results.json"
saved = json.loads(f.read_text(encoding="utf-8"))["krw"]
data, lt = E.load_samples(), E.life_tables()
p = E.make_paths(data["krw"], E.N_PATHS, E.HORIZON_M // 12, E.SEED)


def my_staged(mret, old, new, steps):
    """'부족한 만큼 사고, 넘친 만큼 판다'로 다시 쓴 것."""
    hold = np.tile(old, (len(mret), 1))
    for m in range(12):
        hold = hold * (1 + mret[:, m])
        if (m + 1) % (12 // steps) == 0:
            k = (m + 1) // (12 // steps)
            total = hold.sum(1, keepdims=True)
            goal = total * (old + (new - old) * k / steps)
            fee = E.COST * np.abs(goal - hold).sum(1, keepdims=True)
            hold = goal * (1 - fee / total)
    return hold.sum(1)


print("[G2] 단을 바꾸는 해")
for t in range(1, 30):
    y = 30 - t
    a, b = L.pre_weights("G2", y + 1), L.pre_weights("G2", y)
    if not np.allclose(a, b):
        m = p.block_month[:, t * 12:(t + 1) * 12].astype(float)
        gap = my_staged(m, a, b, 4) - C13.year_gross_staged(m, a, b, 4)
        print(f"  {y}년 전: 주식 {a[:2].sum():.0%} -> {b[:2].sum():.0%}"
              f"  재구현과 최대 차이 {np.abs(gap).max():.1e}")

print("[part_a] 다시 실행한 값과 저장값")
again = C13.part_a(p, lt, data["krw"])
for key in ("G2|quarterly", "G2|monthly"):
    d = again[key]["switch_year_return_diff"]
    s = saved["a_switch"][key]["switch_year_return_diff"]
    gap = max(abs(d[k] - s[k]) for k in d)
    print(f"  {key:13s} p50 {d['p50']:+.3%} 최악 {d['worst']:+.2%}"
          f" 최고 {d['best']:+.2%} 차이 {gap:.1e}")

c = C13.part_c(p)
print("[part_c] 팔아서 맞추기 / 납입금 먼저")
for name in ("trades", "contributions_first"):
    v = c[name]
    print(f"  {name:19s} 회전 {v['turnover_per_year_p50']:.2%}"
          f" 이탈 {v['weight_deviation_p50']:.2%}"
          f" 잔고 {v['balance_at_retirement_p50']:.2f}")
key = "balance_ratio_contrib_first_vs_trades"
print(f"  잔고 비 {c[key]:.4f} (저장 {saved['c_rebalance'][key]:.4f})")

d = C13.part_d(p, lt)
print(f"[part_d] 경로 {d['path_index']}번,"
      f" 5년 실질 수익 {d['five_year_real_return_M3']:+.1%}")
for rule in ("W1", "W2", "W3", "W4a"):
    print(f"  {rule:3s}", " ".join(
        f"{y['real_amount'] / 1e4:4.0f}만" for y in d["rules"][rule]))
full = json.loads(f.read_text(encoding="utf-8"))
print("  결과 파일과 같은가:",
      d["rules"] == full["d_worked_example_krw"]["rules"])
