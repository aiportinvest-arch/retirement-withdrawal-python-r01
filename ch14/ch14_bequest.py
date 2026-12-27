"""14장 (a) 남길 돈 확률과 시작 인출률 고르기. 표준 라이브러리, 가상 수익률·가상 생존율."""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
YEARS = 45


def survival():
    s = [1.0]
    for t in range(YEARS):
        q = min(1.0, 0.006 * 1.11 ** t)       # 가상의 65세 이후 사망률
        s.append(s[-1] * (1 - q))
    s[-1] = 0.0
    return s


def balances(returns, w0, dynamic):
    """해마다 말 잔고. dynamic 이면 남은 해로 나눠 꺼낸다(가상 변형 규칙)."""
    w, out = 1.0, []
    for t, r in enumerate(returns):
        take = max(0.75 * w0, w / max(YEARS - t, 1) * 0.9) if dynamic else w0
        w = max(w - min(take, w), 0.0) * (1 + r)
        out.append(w)
    return out


def bequest_prob(all_bal, S, B):
    dth = [S[t] - S[t + 1] for t in range(YEARS)]
    hit = [sum(d for d, w in zip(dth, bal) if w >= B) for bal in all_bal]
    return statistics.fmean(hit) / sum(dth)


# 1) 손 계산: 3년만, 사망 확률 0.2 / 0.3 / 0.5
dth, end = [0.2, 0.3, 0.5], [0.95, 0.60, 0.20]
for B in (0.0001, 0.5, 1.0):
    got = sum(d for d, w in zip(dth, end) if w >= B)
    print(f"[손 계산] 남길 목표 {B:>6}: 확률 {got:.2f}")

# 2) 격자에서 고르기
rng = random.Random(14)
paths = [[rng.gauss(0.03, 0.10) for _ in range(YEARS)] for _ in range(2000)]
S = survival()
grid = [round(0.02 + 0.0025 * i, 4) for i in range(21)]
for dynamic, name in ((False, "고정 금액"), (True, "잔고 연동(가상)")):
    curve = {w0: [balances(p, w0, dynamic) for p in paths] for w0 in grid}
    print(f"\n[{name}] 남길 목표별 가장 높은 시작 인출률 (80% 기준)")
    for pct in (0, 25, 50, 100):
        B = max(pct / 100, 1e-4)
        ok = [w0 for w0 in grid if bequest_prob(curve[w0], S, B) >= 0.80]
        best = max(ok) if ok else None
        shown = "없음(2%에서도 미달)" if best is None else f"{best:.2%}"
        if best == grid[-1]:
            shown += " (격자 끝)"
        print(f"  목표 {pct:3d}%  {shown}")
    p4 = [bequest_prob(curve[0.04], S, max(b / 100, 1e-4)) for b in (0, 25, 50, 100)]
    print("  4% 일 때 확률:", " / ".join(f"{p:.1%}" for p in p4))
