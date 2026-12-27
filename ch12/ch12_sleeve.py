# 엔진의 사다리(M1~M5)를 읽어, 가상의 1,000만원이 칸마다 얼마씩 가는지와 70% 한도를 본다.
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch12/out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "book4" / "experiments"))
import engine as E  # noqa: E402

MONEY, LIMIT = 10_000_000, 0.70
print("[1] 단별 칸 비중 (원)")
print("  단 | 미국 주식 | 국내 주식 | 국채       | 예금      | 주식 비중")
for rung in E.RUNGS:
    w = E.LADDER[rung]
    won = [round(MONEY * x) for x in w]
    print(f"  {rung} | " + " | ".join(f"{v:9,d}" for v in won) + f" | {w[0] + w[1]:.0%}")

print("\n[2] IRP·DC 의 위험자산 70% 한도 (주식 ETF 를 위험자산으로 셀 때)")
for rung in E.RUNGS:
    risky = E.LADDER[rung][0] + E.LADDER[rung][1]
    over = max(risky - LIMIT, 0)
    print(f"  {rung}: {risky:.0%} -> {'담을 수 있음' if over < 1e-9 else f'초과 {over * MONEY:,.0f}원'}")

print("\n[3] 시장이 움직인 뒤 (M4 로 산 다음 주식 +20%, 채권 0%)")
w = E.LADDER["M4"]
after = [MONEY * w[0] * 1.2, MONEY * w[1] * 1.2, MONEY * w[2], MONEY * w[3]]
total = sum(after)
print(f"  평가액 {total:,.0f}원, 주식 비중 {(after[0] + after[1]) / total:.1%}")
for name, now, target in zip(("미국 주식", "국내 주식", "국채", "예금"), after, w):
    print(f"  {name}: {now:11,.0f} -> 목표 {total * target:11,.0f} (매매 {total * target - now:+11,.0f})")
