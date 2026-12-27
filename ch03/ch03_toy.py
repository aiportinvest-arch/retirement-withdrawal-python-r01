"""3장: 두 통장 규칙을 표준 라이브러리로 다시 쓰고, 손으로 따라갈 8년을 먼저 찍는다. 수익률은 가상이다."""
import random
import statistics
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")


def one_year(a, d, spend, last_ok, years):
    """연초에 생활비를 꺼낸다. a=투자 통장, d=예금 통장. (새 a, 새 d, a 에서 나간 돈, 채운 돈)"""
    paid = min(spend, a + d)
    if years == 0:
        return a - paid, d, paid, 0.0
    from_a = min(paid, a) if last_ok else max(paid - d, 0.0)
    a, d = a - from_a, d - (paid - from_a)
    refill = min(max(years * spend - d, 0.0), a) if last_ok else 0.0
    return a - refill, d + refill, from_a, refill


def run(returns, years, spend=4.0, total=100.0, trace=False):
    a, d, ok, sold, short = total - years * spend, years * spend, True, 0, False
    for t, (path_r, deposit_r) in enumerate(returns):
        want = spend
        short |= a + d < want - 1e-9
        a, d, from_a, refill = one_year(a, d, want, ok, years)
        flag = from_a > 1e-9 and not ok
        sold += flag
        if trace:
            print(f"{t + 1:>2} {'좋음' if ok else '나쁨'} {from_a:6.2f} {refill:6.2f} {a:7.2f} {d:6.2f}"
                  f" {'판 해' if flag else ''}")
        ok = path_r >= 0.0
        a, d = a * (1 + path_r), d * (1 + deposit_r)
    return sold, not short


hand = [(0.08, 0.01), (-0.18, 0.01), (-0.07, 0.01), (0.12, 0.01),
        (0.05, 0.01), (-0.10, 0.01), (0.15, 0.01), (0.03, 0.01)]
print("총 100, 해마다 4, 예금 2년치")
print("해 지난해 투자에서  채움  투자통장 예금통장 (단위: 가상)")
run(hand, 2, trace=True)

random.seed(3)
paths = [[(random.gauss(0.035, 0.095), random.gauss(0.005, 0.015)) for _ in range(35)] for _ in range(3000)]
print("\n가상 3,000경로 35년, 4% 실질 고정")
print("예금  판 횟수  안 거른 비율  끝 잔고  (횟수·잔고는 가운데값)")
for years in (0, 1, 2, 3):
    res = [run(p, years) for p in paths]
    end = []
    for p in paths:
        a, d, ok = 100.0 - years * 4, years * 4.0, True
        for path_r, deposit_r in p:
            a, d, _, _ = one_year(a, d, 4.0, ok, years)
            ok = path_r >= 0
            a, d = a * (1 + path_r), d * (1 + deposit_r)
        end.append(a + d)
    print(f"{years}년 {statistics.median(s for s, _ in res):>8.1f} {sum(k for _, k in res) / len(res):>12.3f}"
          f" {statistics.median(end):>8.1f}")
