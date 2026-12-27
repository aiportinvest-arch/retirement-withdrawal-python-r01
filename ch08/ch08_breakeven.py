# 손익분기 나이와 생존 가중 현재가치를 표준 라이브러리로 다시 쓴다. 사망률은 가상이다.
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

def factor(start):
    months = 12 * (start - 65)
    return round(1 + months * (0.005 if months < 0 else 0.006), 6)

def cumulative(start, age, rate):
    return sum(factor(start) * (1 + rate) ** -(a - 60) for a in range(start, age + 1))

def breakeven(a, b, rate):
    for age in range(b, 111):
        if cumulative(b, age, rate) >= cumulative(a, age, rate):
            return age
    return None

def alive(age):
    return math.exp(-0.075 * (math.exp(0.1 * (age - 60)) - 1))

def pv_ratio(start, rate):
    def pv(st):
        return sum(factor(st) * alive(a) * (1 + rate) ** -(a - 60) for a in range(st, 111))
    return pv(start) / pv(65)

print("배율:", " ".join(f"{s}세={factor(s):.3f}" for s in (60, 62, 64, 65, 66, 68, 70)))
print("손익분기 나이")
print("  비교        할인 0%  실질 1%  실질 2%  실질 3%")
for a, b in ((60, 65), (65, 70), (60, 70), (62, 65), (65, 67)):
    print(f"  {a}→{b}세    " + "".join(f"{breakeven(a, b, r):8d}" for r in (0.0, 0.01, 0.02, 0.03)))
print("생존 가중 현재가치 비율(65세 = 1, 가상 사망률)")
for r in (0.0, 0.02):
    print(f"  할인 {r:.0%} " + " ".join(f"{s}세 {pv_ratio(s, r):.3f}" for s in (60, 62, 65, 67, 70)))
