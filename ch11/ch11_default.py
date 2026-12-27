# 판정 대장(p4_ledger)에서 기본 경로를 규칙대로 다시 끌어내고, 기본값의 비용을 나란히 읽는다.
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch11/out/ 의 출력을 읽는다")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "retirement_site" / "web" / "data" / "ko"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


ledgers = {s: load(f"p4_ledger_{s}.json")["ledger"] for s in ("krw", "usd")}


def passes(row):
    """첫 번째로 구분되는 지표에서 도전 쪽이 낫고, 개선 등가 >= 10bp, 구간 하한 > 0."""
    ci = row["improve_bp_ci95"]
    return row["improve_bp"] >= 10 and ci[0] > 0


print("[1] 여덟 쌍의 개선 등가(bp/년)와 95% 구간")
result = {}
for r_krw, r_usd in zip(ledgers["krw"], ledgers["usd"]):
    name = r_krw["challenger"]
    result[name] = passes(r_krw) and passes(r_usd)
    cell = lambda r: f"{r['improve_bp']:7.1f} [{r['improve_bp_ci95'][0]:7.1f},{r['improve_bp_ci95'][1]:6.1f}]"
    print(f"  {name:6s} 대 {r_krw['baseline']:2s} | 원화 {cell(r_krw)} | 달러 {cell(r_usd)}")

groups = {"일반": ("G2", "G3", "G4"), "연금계좌": ("G1", "G2R")}
fallback = {"일반": "G0", "연금계좌": "M4"}
print("\n[2] 규칙: 두 표본을 모두 통과한 후보가 있으면 그중 1위, 없으면 비교 기준")
for account, names in groups.items():
    ok = [n for n in names if result[n]]
    print(f"  {account}: 통과 {ok or '없음'} -> 기본 {ok[0] if ok else fallback[account]}")

head = load("head.json")
print("\n[3] 결과 파일의 기본값:", head["default_path"]["general"], "/", head["default_path"]["pension_accounts"])
print("\n[4] 대표 상태(남은 30년)에서 경로마다의 비용 — 판정 표본")
units = load("unit_kpis_judged.json")["cells"]
print("  경로 | 전환기 낙폭(하위10%) | 유지확률 | 90세 고갈")
for path in ("G0", "M4", "M3", "G1", "M2", "R0"):
    mdd = load(f"accum_judged_{path}.json")["cells"]["30"]["transition_mdd_p10"]
    k = units[f"{path}|30"]
    print(f"  {path:4s} | {mdd:8.1%}          | {k['p_min']:6.1%}   | {k['p_depleted_90']:6.1%}")
