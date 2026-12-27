"""13장 (a) 단을 내리는 해를 한 번에 / 나눠서 옮기기. 표준 라이브러리, 가상 월 수익률."""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
COST = 0.001
M5 = [0.70, 0.30, 0.00]   # 미국 주식, 한국 주식, 채권
M4 = [0.50, 0.20, 0.30]


def one_year(months, old, new, steps, log=None):
    """잔고 1로 시작해 steps 번에 나눠 옮긴다(0이면 연초에 한 번)."""
    if steps == 0:
        fee = COST * sum(abs(n - o) for n, o in zip(new, old))
        hold = [w * (1 - fee) for w in new]
    else:
        hold = list(old)
    done = 0
    for m, rets in enumerate(months, start=1):
        hold = [h * (1 + r) for h, r in zip(hold, rets)]
        if steps and m % (12 // steps) == 0 and done < steps:
            done += 1
            total = sum(hold)
            goal = [(o + (n - o) * done / steps) * total for o, n in zip(old, new)]
            traded = sum(abs(g - h) for g, h in zip(goal, hold))
            hold = [g * (total - COST * traded) / total for g in goal]
            if log is not None:
                log.append((m, total, traded, hold[0] + hold[1]))
    return sum(hold)


# 1) 손으로 따라가는 한 해: 주식이 상반기에 내리고 하반기에 오른다
stock = [-0.05, -0.04, -0.03, -0.02, 0.00, -0.01, 0.02, 0.03, 0.01, 0.02, 0.03, 0.02]
months = [[s, s, 0.003] for s in stock]
log = []
quarterly = one_year(months, M5, M4, 4, log)
once = one_year(months, M5, M4, 0)
print("[손 계산] 분기 말 / 거래 전 잔고 / 거래 금액 / 거래 뒤 주식 비중")
for m, total, traded, eq in log:
    print(f"  {m:2d}월말  {total:.4f}  {traded:.4f}  {eq / sum([total]):.1%}")
print(f"  한 번에 {once:.4f} / 분기 {quarterly:.4f} / 차이 {quarterly / once - 1:+.2%}")

# 2) 가상의 해 4,000개: 분포의 모양
rng = random.Random(13)
years = []
for _ in range(4000):
    yr = []
    for _ in range(12):
        common = rng.gauss(0.0, 0.045)
        yr.append([0.006 + common, 0.004 + 0.8 * common + rng.gauss(0, 0.03), 0.003 + rng.gauss(0, 0.008)])
    years.append(yr)
base = [one_year(y, M5, M4, 0) for y in years]
print("\n[분포] 나눠서 / 한 번에 - 1 (가상 4,000해)")
for steps, name in ((4, "분기 4번"), (12, "매달 12번")):
    d = sorted(one_year(y, M5, M4, steps) / b - 1 for y, b in zip(years, base))
    print(f"  {name:6s} 하위5% {d[200]:+.2%}  가운데 {statistics.median(d):+.2%}  상위5% {d[3799]:+.2%}"
          f"  최악 {d[0]:+.2%}  최고 {d[-1]:+.2%}")

# 3) 주식 기대수익을 0으로 두면 가운데값이 어디로 가는가
flat = [[[r[0] - 0.006, r[1] - 0.004, r[2]] for r in y] for y in years]
d = [one_year(y, M5, M4, 4) / one_year(y, M5, M4, 0) - 1 for y in flat]
print(f"\n[주식 평균 0] 분기 나눠 옮기기 차이 가운데값 {statistics.median(d):+.2%}")
