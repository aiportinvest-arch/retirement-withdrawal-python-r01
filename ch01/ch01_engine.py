"""1장: 실제 엔진으로 대장의 점추정을 다시 만들고 판정 규칙을 확인한다."""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch01/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "book4"
sys.path.insert(0, str(ROOT / "experiments"))
import numpy as np
import engine as E
import lifecycle as L

data, lt = E.load_samples(), E.life_tables()
S = E.survival_mort(lt, "u", 65)
S35 = E.survival_mort(lt, "u", 35)
ANN = np.array([E.annuity_factor(S, t) for t in range(len(S))])
STATE = dict(N=30, balance_multiple=1.0, contrib_pct=0.0833,
             target_pct=0.60, pension_pct=None, hc="neutral", rule="W2")


def judge(row):
    """처음 구분된 지표에서 정한다. 통과에는 세 조건이 모두 필요하다."""
    lv = next((x for x in row["levels"] if x["distinguishable"]), None)
    better = lv is not None and lv["diff_better_positive"] > 0
    big = row["improve_bp"] >= 10 and row["improve_bp_ci95"][0] > 0
    return (lv and lv["level"]), bool(better and big)


def p_min(paths, mean, name, delta=0.0):
    res = L.simulate(paths, mean, S35, S, ANN, path=name, delta=delta, **STATE)
    return L.life_kpis(res, S, full=False)["p_min"]


def bisect(paths, mean, goal, base):
    lo, hi = -0.03, 0.03
    while hi - lo > 1e-5:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p_min(paths, mean, base, mid) < goal else (lo, mid)
    return (lo + hi) / 2 * 1e4


for smp, seed in (("krw", E.SEED), ("usd", E.SEED + 1)):
    rows = data[smp]
    paths = E.make_paths(rows, E.N_PATHS, 85, seed, keep_month=False)
    # 해마다의 '주식형(M5) - 예금' 초과수익 평균: 소득 시나리오의 기준값
    y = (1 + rows[E.BLOCKS]).groupby(rows.index.year).prod()
    mean = float((y.to_numpy() @ E.LADDER["M5"] - y["CASH"]).mean())
    f = ROOT / "results" / "ko" / "ch01" / f"p4_ledger_{smp}.json"
    book = json.loads(f.read_text(encoding="utf-8"))["ledger"]
    verdict = [judge(r) for r in book]
    assert all(v == (r["deciding_level"], r["passed_in_sample"])
               for v, r in zip(verdict, book))
    print(f"[{smp}] {len(rows)}개월, 결정 단계", [v[0] for v in verdict],
          "통과", sum(v[1] for v in verdict))
    for row in (book[0], book[3]):
        ch, base = row["challenger"], row["baseline"]
        a, b = p_min(paths, mean, ch), p_min(paths, mean, base)
        print(f" {ch}:{base} 재계산 {a:.4f}/{b:.4f}"
              f" {bisect(paths, mean, a, base):7.1f}bp")
        print(f" {ch}:{base} 대장   {row['challenger_kpis']['p_min']:.4f}/"
              f"{row['baseline_kpis']['p_min']:.4f} {row['improve_bp']:7.1f}bp")
    g0 = p_min(paths, mean, "G0")
    for post in ("M2", "M3", "M4", "M5"):          # 판정 밖의 확인
        L.POST["G2"] = post                         # 메모리에서만 바꾼다
        print(f" G2(은퇴 뒤 {post}) {p_min(paths, mean, 'G2'):.4f}  G0 {g0:.4f}")
    L.POST["G2"] = "M2"
