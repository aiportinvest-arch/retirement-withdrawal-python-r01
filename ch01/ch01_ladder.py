"""1장: 단 일정과 개선 등가 이분법을 표준 라이브러리로 다시 쓴다(가상 자료)."""
import random
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
EQUITY = {1: .20, 2: .35, 3: .50, 4: .70, 5: 1.0}
# (시작 단, 줄이기 시작, 줄이기 끝, 착륙 단). 해 = 은퇴까지 남은 해
SCHEDULE = {"G0": (5, None, None, 5), "G1": (4, 20, 5, 2),
            "G2": (5, 5, 0, 2), "G2R": (4, 5, 0, 2), "G3": (5, 15, 0, 2)}


def rung(path, left):
    start, begin, end, land = SCHEDULE[path]
    if begin is None or left >= begin:
        return start
    if left <= end:
        return land
    done = (begin - left) / (begin - end)          # 0 -> 1 진행률
    return int(start + (land - start) * done + .5)


def survive(path, delta, draws, proportional=False):
    """30년 적립, 30년 인출에서 생활비를 거르지 않은 경로의 비율."""
    ok = 0
    for years in draws:
        money, need = 1.0, 0.6                     # 적립액 1배, 생활비 60%
        for t, (stock, safe) in enumerate(years):
            if t < 30:
                share = EQUITY[rung(path, 30 - t)]
                money += .0833                     # 납입
            else:
                if t == 30 and proportional:
                    need = money * .04
                share = EQUITY[4 if path == "G3" else rung(path, 0)]
                if money < need:
                    break
                money -= need
            money *= 1 + share * stock + (1 - share) * safe + delta
        else:
            ok += 1
    return ok / len(draws)


def improve_bp(challenger, base, draws, span=.03):
    goal = survive(challenger, 0, draws)
    lo, hi = -span, span
    if not survive(base, lo, draws) <= goal <= survive(base, hi, draws):
        return "범위 밖"
    for _ in range(14):
        mid = (lo + hi) / 2
        if survive(base, mid, draws) < goal:
            lo = mid
        else:
            hi = mid
    return f"{(lo + hi) / 2 * 1e4:.1f}bp"


left = (30, 20, 15, 10, 6, 5, 4, 3, 2, 1, 0)
print("남은해" + "".join(f"{y:>4}" for y in left))
for name in SCHEDULE:
    print(f"{name:<6}" + "".join(f"  M{rung(name, y)}" for y in left))
random.seed(7)
draws = [[(random.gauss(.055, .19), random.gauss(.012, .05))
          for _ in range(60)] for _ in range(1500)]
print("\n경로  잔고의 4%  연봉의 60%")
for name in SCHEDULE:
    print(f"{name:<5} {survive(name, 0, draws, True):8.3f}"
          f" {survive(name, 0, draws):10.3f}")
for span in (.03, .001):
    print(f"G2 대 G0, 탐색 +-{span * 1e4:.0f}bp:",
          improve_bp("G2", "G0", draws, span))
