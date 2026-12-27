"""6장 (b): 실제 생명표로 엔진을 불러 결과 파일의 표를 다시 만든다."""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없으면 ch06/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np
import engine as E

saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch06" / "results.json").read_text(encoding="utf-8"))
tables = E.life_tables()
cohort = E.projected_tables(tables)


def facts(S, age):
    out = {"life_expectancy": float(S[1:].sum() + 0.5)}
    out.update({f"p_alive_{a}": float(S[a - age]) for a in (85, 90, 95, 100)})
    out["fair_annuity_payout_real0"] = 1 / E.annuity_factor(S, 0, 0.0)
    out["fair_annuity_payout_real2"] = 1 / E.annuity_factor(S, 0, 0.02)
    return out


gap, table = 0.0, {}
for age in (55, 60, 65):
    proj = {k: cohort(k, age) for k in ("u", "m", "f")}
    for m in ("u", "m", "f", "j"):
        for name, src, key in (("기간", tables, "facts_base"), ("장래", proj, "facts_projection")):
            mine = facts(E.survival_mort(src, m, age), age)
            table[(name, age, m)] = mine
            gap = max(gap, max(abs(mine[x] - saved[key][f"{age}|{m}"][x]) for x in mine))
print(f"칸 {len(table)}개 x 항목 7개, 저장값과 최대 차이 {gap:.1e}")
print("생명표    나이 사망률  기대여명  85세    90세    95세   100세   지급률0%  지급률2%")
for (name, age, m), v in table.items():
    if name == "기간" or (age == 65 and m in ("u", "j")):
        print(f"{name}   {age:>3}  {m:<3}  {v['life_expectancy']:8.2f}" + "".join(f"{v[f'p_alive_{a}']:8.1%}" for a in (85, 90, 95, 100))
              + f"{v['fair_annuity_payout_real0']:9.2%}{v['fair_annuity_payout_real2']:9.2%}")
q = tables["u"]
print("65세 남녀 통합 사망확률 q: " + "  ".join(f"{a}세 {q[a]:.4f}" for a in (65, 75, 85, 95, 100, 109, 110)))
