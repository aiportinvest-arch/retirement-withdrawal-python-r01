# 은퇴 뒤 배분 사다리와 G3post 를 표준 라이브러리로 다시 쓰고 가상 수익률로 비교한다.
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
STOCK = {"M1": 0.20, "M2": 0.35, "M3": 0.50, "M4": 0.70, "M5": 1.00}

def rung_at(alloc, t):
    if alloc != "G3post":
        return alloc
    step = 2 + 2 * min(t, 10) / 10
    return "M%d" % math.floor(step + 0.5)

def market(seed, years=36):
    rng = random.Random(seed)
    return [(rng.gauss(0.055, 0.17), rng.gauss(0.010, 0.045)) for _ in range(years)]

def alive(t):
    return math.exp(-0.09 * (math.exp(0.095 * t) - 1) / 0.95)

def run(alloc, w0, path):
    bal, fail_year = 1.0, len(path)
    for t, (r_s, r_b) in enumerate(path):
        paid = min(w0, max(bal, 0.0))
        if paid < 0.75 * w0 - 1e-12 and fail_year == len(path):
            fail_year = t
        eq = STOCK[rung_at(alloc, t)]
        bal = (bal - paid) * (1 + eq * r_s + (1 - eq) * r_b)
    return fail_year

def keep_prob(alloc, w0, paths):
    total = 0.0
    for p in paths:
        f = run(alloc, w0, p)
        total += 1.0 if f == len(p) else 1.0 - alive(f)
    return total / len(paths)

paths = [market(s) for s in range(4000)]
# 나쁜 순서: 은퇴 첫 5년의 주식 누적 수익이 하위 10%인 경로
first5 = sorted(range(len(paths)), key=lambda i: math.prod(1 + r[0] for r in paths[i][:5]))
bad = [paths[i] for i in first5[: len(paths) // 10]]

print("G3post 의 단:", " ".join(f"{t}년={rung_at('G3post', t)}" for t in (0, 2, 3, 5, 7, 8, 10, 20)))
names = ["M1", "M2", "M3", "M4", "M5", "G3post"]
print("배분      " + "".join(f"{n:>8}" for n in names))
for w0 in (0.03, 0.04, 0.05):
    print(f"전체 {w0:.0%}  " + "".join(f"{keep_prob(n, w0, paths):8.1%}" for n in names))
for w0 in (0.04, 0.05):
    print(f"나쁜 {w0:.0%}  " + "".join(f"{keep_prob(n, w0, bad):8.1%}" for n in names))
