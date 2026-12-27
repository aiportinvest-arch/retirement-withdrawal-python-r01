# 브리지 648칸을 짝지어 "어느 시작 나이가 어떤 지표에서 나았나"를 센다. 인출 격자의 연금 값도 읽는다.
import itertools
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
saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch08" / "results.json").read_text(encoding="utf-8"))
B = saved["bridge"]
AXES = (("krw", "usd"), ("u", "j"), (0.015, 0.02, 0.03), (0.035, 0.04, 0.045), ("W2", "W4a"), ("M2", "M3", "M4"))
TESTS = [("60세의 유지 확률이 셋 중 최저(동률 포함)", lambda a, b, c: a["p_min_total"] <= min(b["p_min_total"], c["p_min_total"])),
         ("70세의 85세 고갈이 65세보다 큼", lambda a, b, c: c["p_depleted_85"] > b["p_depleted_85"]),
         ("70세의 95세 고갈이 65세 이하", lambda a, b, c: c["p_depleted_95"] <= b["p_depleted_95"]),
         ("70세의 생존 가중 고갈이 65세 이하", lambda a, b, c: c["p_depleted_surv_portfolio"] <= b["p_depleted_surv_portfolio"]),
         ("70세의 유지 확률이 65세보다 높음", lambda a, b, c: c["p_min_total"] > b["p_min_total"]),
         ("70세의 평균 부족분이 65세보다 작음", lambda a, b, c: c["mean_shortfall_total"] < b["mean_shortfall_total"])]
combos = list(itertools.product(*AXES))
print("칸 수:", len(B), " 묶음 수:", len(combos))
for name, test in TESTS:
    for rule in ("W2", "W4a"):
        hits = total = 0
        for smp, m, s, w, r, a in combos:
            if r != rule:
                continue
            a60, a65, a70 = (B[f"{smp}|{m}|{s}|{x}|{w}|{r}|{a}"] for x in (60, 65, 70))
            hits, total = hits + test(a60, a65, a70), total + 1
        print(f"  {name} [{rule}]: {hits}/{total}")

grid = ROOT / "retirement_site" / "web" / "data" / "ko" / "draw_krw_65_u_W2_b0.json"
cell = json.loads(grid.read_text(encoding="utf-8"))["cells"]["0.040|M3"]
print("인출 격자(원화, 65세, W2, 4%, M3)의 최소 생활 미달 확률")
print(f"  연금 없음 {cell['p_short']['0.75target']:.4%}")
for share, v in sorted(cell["pension"].items()):
    print(f"  연금 {float(share):.0%}   {v['p_short']['0.75target']:.4%}  평균 부족분 {v['mean_shortfall']['0.75target']:.4f}")
