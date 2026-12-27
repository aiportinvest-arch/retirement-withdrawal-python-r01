"""5장 (b): 보정 결과 파일에서 90% 를 지키는 가장 높은 시작 인출률을 다시 고르고, 기준을 바꿔 본다."""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없으면 ch05/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
cells = json.loads((ROOT / "book4" / "results" / "ko" / "ch05" / "calibrated.json").read_text(encoding="utf-8"))["cells"]


def pick(curve, need=0.90):
    ok = [p["w0"] for p in curve if p["p_min"] >= need]
    return max(ok) if ok else None


bad = [k for k, v in cells.items() if pick(v["curve"]) != (v["calibrated"] or {}).get("w0")]
print(f"칸 {len(cells)}개를 곡선에서 다시 골라 저장값과 비교: 어긋난 칸 {len(bad)}개")
print("W1 가운데 90% 를 지키는 값이 있는 칸:", sum(1 for k, v in cells.items() if "|W1|" in k and v["calibrated"]))
print("[1] M3, 남녀 통합: 최소 생활 유지 확률 기준을 바꾸면 허락되는 시작 인출률")
print("  표본 규칙 " + "".join(f"{int(x * 100):>8}%" for x in (0.85, 0.90, 0.95)))
for smp in ("krw", "usd"):
    for rule in ("W2", "W3", "W4a", "W4b"):
        vals = [pick(cells[f"{smp}|u|{rule}|M3"]["curve"], x) for x in (0.85, 0.90, 0.95)]
        print(f"  {smp}  {rule:<4}" + "".join(f"{'없음' if v is None else format(v, '.2%'):>9}" for v in vals))

print("[2] 달러 M3: 2.0%~7.0% 격자에서 p_min 이 90% 를 지나는 자리")
for rule in ("W2", "W3"):
    pts = {round(p["w0"], 4): p["p_min"] for p in cells[f"usd|u|{rule}|M3"]["curve"]}
    print(f"  {rule}: " + "  ".join(f"{w:.2%}->{pts[w]:.1%}" for w in (0.035, 0.04, 0.0425, 0.045, 0.05)))

print("[3] 배분 네 개, 두 표본 전부에서 (보정된 자리의 값)")
top_ce = more_spent = guard_low = 0
for smp in ("krw", "usd"):
    for al in ("M2", "M3", "M4", "M5"):
        c = {r: cells[f"{smp}|u|{r}|{al}"]["calibrated"] for r in ("W2", "W3", "W4a", "W4b")}
        top_ce += sum(max(c, key=lambda r: c[r]["ce"][g]) == "W3" for g in ("1.93", "3.12", "5.06"))
        more_spent += sum(c[r]["withdraw_real_p50"] > c["W2"]["withdraw_real_p50"] for r in ("W3", "W4a", "W4b"))
        guard_low += max(c["W4a"]["w0"], c["W4b"]["w0"]) < min(c["W2"]["w0"], c["W3"]["w0"])
print(f"  W3 의 위험조정 인출액이 1등인 칸 {top_ce}/24,  W2 보다 더 쓴 칸 {more_spent}/24,  가드레일이 가장 낮게 시작한 조합 {guard_low}/8")
