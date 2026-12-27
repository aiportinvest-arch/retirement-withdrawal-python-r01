"""6장 (a): 생존확률, 부부의 마지막 생존자, 기대여명, 공정 종신연금 지급률을 표준 라이브러리로 다시 쓴다.
사망확률은 가상(지수적으로 커지는 모양)이다."""
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
LAST = 110


def q_made_up(age, level):
    """가상 사망확률: level 에서 시작해 한 살마다 약 10% 씩 커진다."""
    return 1.0 if age >= LAST else min(1.0, level * math.exp(0.105 * (age - 65)))


def alive_curve(age0, level):
    s = [1.0]
    for age in range(age0, LAST + 1):
        s.append(s[-1] * (1.0 - q_made_up(age, level)))
    return s                       # s[k] = age0 에서 k 년 뒤 그해 초에 살아 있을 확률


def pv_factor(s, rate):
    return sum(p / (1.0 + rate) ** k for k, p in enumerate(s))


man = alive_curve(65, 0.0100)
woman = alive_curve(65, 0.0055)
couple = [1.0 - (1.0 - a) * (1.0 - b) for a, b in zip(man, woman)]

print("[1] 손으로 따라가기: 남자 65세부터 세 해 (가상 사망확률)")
p = 1.0
for age in (65, 66, 67):
    q = q_made_up(age, 0.0100)
    print(f"  {age}세: q={q:.6f}  살아남을 확률 {p:.6f} x (1-q) = {p * (1 - q):.6f}")
    p *= 1 - q

print("[2] 기대여명과 나이별 생존확률")
print("  누구     기대여명   85세    90세    95세   100세")
for name, s in (("남", man), ("여", woman), ("부부", couple)):
    e = sum(s[1:]) + 0.5
    print(f"  {name:<4}  {e:8.2f}  " + "  ".join(f"{s[a - 65]:6.1%}" for a in (85, 90, 95, 100)))

print("[3] 공정 종신연금 지급률 = 1 / 생존 가중 현재가치 합")
for name, s in (("남", man), ("부부", couple)):
    print(f"  {name}: " + "  ".join(f"실질 {r:.0%} -> {1 / pv_factor(s, r):.2%}" for r in (0.0, 0.02, 0.04)))

print("[4] 고갈 나이가 같아도 '살아서 겪을' 확률은 다르다")
for deplete_age in (85, 90, 95):
    k = deplete_age - 65
    print(f"  {deplete_age}세에 고갈 -> 남 {man[k]:.1%}  부부 {couple[k]:.1%}")
