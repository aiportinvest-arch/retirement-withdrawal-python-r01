# 결과 파일 ch11/results.json 의 순서와 판정 표본을 직접 만든 비교 함수로 다시 확인한다.
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch11/out/ 의 출력을 읽는다")
    sys.exit(2)
from ch11_order import better  # noqa: E402  (같은 폴더의 재구현)

R = json.loads((Path(os.environ["AIPORT_ROOT"]) / "book4" / "results" / "ko" / "ch11" / "results.json")
               .read_text(encoding="utf-8"))
POL = ("A", "B", "C")

checked = same = 0
for key, table in R["tables"].items():
    wins = dict.fromkeys(POL, 0)
    for i, a in enumerate(POL):
        for b in POL[i + 1:]:
            sign, level = better(table["kpis"][a], table["kpis"][b], R["meta"]["tie_tolerance"])
            if sign:
                wins[a if sign > 0 else b] += 1
            saved = table["pairs"][f"{a}-{b}"]
            checked += 1
            same += saved["decided_at"] == level and saved["better"] == {1: a, -1: b, 0: None}[sign]
    assert sorted(POL, key=lambda p: -wins[p]) == table["order"], key
print(f"[1] 표 {len(R['tables'])}개의 정책 쌍 {checked}개 중 일치 {same}개, 순서는 모두 일치")

print("\n[2] 판정 표본의 순서와 갈린 단계 (남은 해별)")
for ytr in (0, 5, 10, 15, 20, 25, 30, 35):
    t = R["tables"][f"judged|{ytr}"]
    steps = "/".join(str(t["pairs"][p]["decided_at"] or "-") for p in ("A-B", "A-C", "B-C"))
    gap = t["pairs"]["B-C"]["delta_p_min"]
    print(f"  {ytr:2d}년: {'>'.join(t['order'])}  갈린 단계 {steps}  B-C 유지확률 차 {gap * 100:+.2f}%p")

print("\n[3] 격자의 '1위' 비율에 동률이 얼마나 섞였나 (원화·달러, F0 1.2 이상)")
DATA = Path(os.environ["AIPORT_ROOT"]) / "retirement_site" / "web" / "data" / "ko"
for sample in ("krw", "usd"):
    states = {}
    for f in sorted(DATA.glob(f"levers_{sample}_*_t*.json")):
        _, _, pol, ytr, hc, tgt = f.stem.split("_")
        for key, c in json.loads(f.read_text(encoding="utf-8"))["cells"].items():
            if c["F0"] >= 1.2:
                states.setdefault((ytr, hc, tgt, key), {})[pol] = c["base"]["p_min"]
    n = len(states)
    first = sum(max(POL, key=lambda p: v[p]) == "A" for v in states.values())
    alone = sum(v["A"] > max(v["B"], v["C"]) + 1e-9 for v in states.values())
    tied = sum(max(v.values()) - min(v.values()) <= 1e-9 for v in states.values())
    print(f"  {sample}: 칸 {n:,}개 | A가 1위로 센 비율 {first / n:.1%} | A 혼자 1위 {alone / n:.1%} | 셋 다 동률 {tied / n:.1%}")
