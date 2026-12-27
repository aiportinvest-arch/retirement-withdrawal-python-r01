# 9장 결과 576칸에서 순서의 순위를 묶음마다 센다.
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch09/out/ 의 출력을 읽는다")
    sys.exit(2)
src = Path(os.environ["AIPORT_ROOT"]) / "book4" / "results" / "ko" / "ch09" / "results.json"
cells = json.loads(src.read_text(encoding="utf-8"))["cells"]
O = ["O1", "O2", "O3", "O4"]
TOT = {300000000: "3억", 600000000: "6억", 1200000000: "12억"}
MIX = ["pension_heavy", "balanced", "taxable_heavy"]
groups = list(itertools.product(("krw", "usd"), ("u", "j"), TOT, MIX, ("W2", "W4a"), ("0.05", "0.1")))
least, most, gap_keep = Counter(), Counter(), []
miss = Counter()
for s, m, t, mix, rule, rt in groups:
    v = {o: cells[f"{s}|{m}|{t}|{mix}|{o}|{rule}|{rt}"] for o in O}
    tax = {o: v[o]["tax_paid_real_life_p50"] for o in O}
    least[min(tax, key=tax.get)] += 1
    most[max(tax, key=tax.get)] += 1
    if min(tax, key=tax.get) != "O4":
        miss[(TOT[t], mix)] += 1
    k = [v[o]["p_min_after_tax"] for o in O]
    gap_keep.append(max(k) - min(k))
print("칸 수:", len(cells), " 묶음 수:", len(groups))
print("평생 세금이 가장 적은 순서:", dict(sorted(least.items())))
print("평생 세금이 가장 많은 순서:", dict(sorted(most.items())))
print("O4 가 1위가 아닌 묶음:", sum(miss.values()))
for key, n in sorted(miss.items()):
    print(f"  총액 {key[0]}, {key[1]}: {n}")
print(f"순서에 따른 세후 최소 생활 유지 확률의 최대 차이: {max(gap_keep):.3%}")
print()
print("원화, 통합 사망률, W2, 5% — 평생 세금(시작 총액 대비)")
for t in TOT:
    for mix in MIX:
        row = [cells[f"krw|u|{t}|{mix}|{o}|W2|0.05"]["tax_paid_real_life_p50"] for o in O]
        print(f"  {TOT[t]:>3s} {mix:14s}" + " ".join(f"{x:6.2%}" for x in row))
