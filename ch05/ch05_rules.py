"""5장 (a): 다섯 인출 규칙을 표준 라이브러리로 다시 쓰고, 가상의 시장 한 줄에서 금액을 따라간다."""
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True

FIRST = 0.04                 # 첫해 인출 (은퇴 잔고 1)
INFL = 0.025                 # 가상 물가
YEARS = 25
GROWTH = [0.78, 0.88, 1.12, 1.18, 1.15, 1.04] + [1.05] * 6 + [0.85, 0.92] + [1.04] * 11   # 가상 실질 총수익


def factor(t, rate=0.02):
    """나이 65+t 에서 남은 해의 생존 가중 현재가치 합. 생존은 가상의 직선 모양."""
    def alive(k):
        return max(0.0, 1.0 - (k / 40.0) ** 2)
    base = alive(t)
    return sum(alive(t + k) / base / (1 + rate) ** k for k in range(40 - t))


def simulate(rule):
    money, last, peak, floor, price = 1.0, FIRST, FIRST, 0.0, 1.0
    out = []
    ratio0 = 1.0 / (FIRST * factor(0))
    for t in range(YEARS):
        if rule == "W1":
            want = FIRST / price
        elif rule == "W2":
            want = FIRST
        elif rule == "W3":
            want = max(0.75 * FIRST, FIRST * factor(0) * money / factor(t))
        else:
            step = 0.10 if rule == "W4a" else 0.20
            want = FIRST
            if t > 0:
                gauge = money / (last * factor(t)) / ratio0
                want = last * (1 - step) if gauge < 0.8 else last * (1 + step) if gauge > 1.2 else last
                want = max(want, floor)
            peak = max(peak, want)
            floor = max(floor, (1 - step) * peak)
        paid = min(want, max(money, 0.0))
        out.append(paid)
        money = (money - paid) * GROWTH[t]
        price *= 1 + INFL
        if paid > 0:
            last = want
    return out, money


print("가상 실질 총수익 앞 6해:", " ".join(f"{g:.2f}" for g in GROWTH[:6]), "| 13~14해차:", GROWTH[12], GROWTH[13])
print("해마다 꺼낸 실질 금액 (은퇴 잔고 = 100 일 때)")
runs = {r: simulate(r) for r in ("W1", "W2", "W3", "W4a", "W4b")}
print("  해차" + "".join(f"{r:>7}" for r in runs))
for year in (1, 2, 3, 4, 5, 6, 7, 13, 14, 15, 25):
    print(f"  {year:>4}" + "".join(f"{v[0][year - 1] * 100:7.2f}" for v in runs.values()))
print("합계  " + "".join(f"{sum(v[0]) * 100:7.1f}" for v in runs.values()))
print("남은 잔고" + "".join(f"{v[1] * 100:7.1f}" for v in runs.values()))
print("첫해의 75% 아래 해" + "".join(f"  {r}={sum(x < 0.75 * FIRST - 1e-12 for x in v[0])}" for r, v in runs.items()))
