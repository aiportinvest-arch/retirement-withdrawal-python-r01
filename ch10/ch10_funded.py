# 적립충분도 F0 를 표준 라이브러리로 다시 쓴다. 생명표는 가상이다(사망률이 나이에 따라 지수로 느는 모양).
import math
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
DISC, GROW = 0.02, 0.01

def qx(age):
    """가상 사망률: 40세 0.1%에서 시작해 해마다 9.5%씩 커진다."""
    return min(1.0, 0.001 * math.exp(0.095 * (age - 40)))

def survival(age0, last=110):
    s, out = 1.0, []
    for age in range(age0, last + 1):
        out.append(s)
        s *= 1 - qx(age)
    return out + [0.0]

def annuity(age_retire):
    s = survival(age_retire)
    return sum(p / (1 + DISC) ** k for k, p in enumerate(s))

def funded(n, bal, con, tgt, pension=None, delay=0):
    """n: 은퇴까지 남은 해, bal: 지금 잔고(연봉 배수), con: 적립률, tgt·pension: 은퇴 직전 연봉 대비."""
    age_now, years = 65 - n, n + delay
    s = survival(age_now)
    saving = sum(con * ((1 + GROW) / (1 + DISC)) ** k * s[k] for k in range(years))
    scale = (1 + GROW) ** max(years - 1, 0)                 # 은퇴 직전 연봉
    today = s[years] / (1 + DISC) ** years                  # 은퇴일의 1원을 오늘 값으로
    need = tgt * scale * annuity(65 + delay) * today
    have_pen = 0.0 if pension is None else pension * scale * annuity(65 + delay) * today
    return (bal + saving + have_pen) / need, saving, need

def bucket(f):
    for hi, name in ((0.6, "0.6 미만"), (0.8, "0.6~0.8"), (1.0, "0.8~1.0"), (1.2, "1.0~1.2")):
        if f < hi:
            return name
    return "1.2 이상"


print("[1] 30년 남음, 잔고 연봉 1배, 적립 8.33%, 목표 60%")
f, saving, need = funded(30, 1.0, 0.0833, 0.60)
print(f"  지금 잔고 1.000 + 남은 적립의 현재가치 {saving:.3f} = {1 + saving:.3f}")
print(f"  목표 생활비의 현재가치 {need:.3f} (65세 연금계수 {annuity(65):.2f})")
print(f"  F0 = {f:.3f} -> 구간 {bucket(f)}")

print("\n[2] 입력 하나를 바꿨을 때의 F0 (같은 가상 생명표)")
print("  남은 해·잔고  | 기준  | +2년  | +5년  | 적립12% | 연금30%")
for n, bal in ((10, 2.0), (15, 1.0), (20, 1.0), (30, 0.5)):
    row = [funded(n, bal, 0.0833, 0.60)[0], funded(n, bal, 0.0833, 0.60, delay=2)[0],
           funded(n, bal, 0.0833, 0.60, delay=5)[0], funded(n, bal, 0.12, 0.60)[0],
           funded(n, bal, 0.0833, 0.60, pension=0.30)[0]]
    print(f"  {n:2d}년·{bal:.1f}배   | " + " | ".join(f"{x:.3f}" for x in row))
