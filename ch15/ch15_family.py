"""15장 (a) 생활비 통장 + 다음 세대 통장. 표준 라이브러리, 가상 수익률·가상 부부 생존율."""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
YEARS = 40
rng = random.Random(15)


def couple_death_weights():
    """두 사람 중 마지막 생존자의 사망 확률(가상)."""
    alive = lambda t, k: statistics.fmean([1.0]) * pow(2.718281828, -k * (pow(1.11, t) - 1) / 0.104)
    s = [1 - (1 - alive(t, 0.006)) * (1 - alive(t, 0.0045)) for t in range(YEARS)] + [0.0]
    return [s[t] - s[t + 1] for t in range(YEARS)]


W = couple_death_weights()
PATHS = []
for _ in range(3000):
    rows = [(rng.gauss(0.055, 0.17), rng.gauss(0.025, 0.04)) for _ in range(YEARS)]
    PATHS.append((rows, rng.choices(range(YEARS), weights=W)[0]))
MIX = {"M2": 0.35, "M3": 0.50, "M5": 1.00}


def run(split, living, heirs, w0):
    ok, legacy = 0, []
    for rows, death in PATHS:
        a, short = 1.0, False
        for t, (stock, bond) in enumerate(rows[:death + 1]):
            if a < w0 - 1e-12:
                short = True
            a = max(a - w0, 0.0) * (1 + MIX[living] * stock + (1 - MIX[living]) * bond)
        nxt = 1.0
        for stock, bond in rows[:death + 1]:
            nxt *= 1 + MIX[heirs] * stock + (1 - MIX[heirs]) * bond if heirs else 1.0
        ok += not short
        legacy.append(a * split + (nxt * (1 - split) if heirs else 0.0))
    return ok / len(PATHS), statistics.median(legacy)


print("구성            첫해 인출(가족 대비)  부모 유지  다음 세대 가운데값")
for equal in (False, True):
    print("-- 가족 전체 4% 로 맞춤" if equal else "-- 생활비 통장의 4%")
    for split, living, heirs in ((1.0, "M3", None), (0.7, "M2", "M5"), (0.5, "M2", "M5")):
        w0 = 0.04 / split if equal else 0.04
        p, med = run(split, living, heirs, w0)
        name = f"{split:.0%} {living}+{heirs}" if heirs else f"한 계좌 {living}"
        print(f"{name:14s}  {w0 * split:6.1%}            {p:7.1%}     {med:6.2f}")
