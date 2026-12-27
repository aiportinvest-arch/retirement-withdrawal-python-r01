# 네 인출 순서와 세금을 표준 라이브러리로 다시 쓴다. 수익률 고정 4%, 물가 2%의 가상 30년.
import sys

sys.stdout.reconfigure(encoding="utf-8")
M = 10_000  # 만 원 단위 표시
LINE, RET_TAX, TOTAL = 15_000_000, 0.05, 600_000_000

def one_year(order, b, need, year):
    limit = b["P"] / (11 - year) * 1.2 if year <= 10 else float("inf")
    take = {"T": 0.0, "I": 0.0, "P": 0.0}

    def pull(key, cap):
        amt = max(min(need - sum(take.values()), cap - take[key], b[key] - take[key]), 0.0)
        take[key] += amt

    if order == "O1":
        for key in "TIP":
            pull(key, float("inf"))
    elif order == "O3":
        total = b["T"] + b["I"] + b["P"]
        take = {k: b[k] * need / total for k in take}
    else:
        pull("P", limit if order == "O2" else min(limit, b["X"] + b["R"] + LINE))
        for key in ("I", "T"):
            pull(key, float("inf"))
        pull("P", float("inf"))  # 다른 계좌가 비면 연금에서 마저 꺼낸다
    gain = max(1 - b["Tb"] / b["T"], 0.0) if b["T"] > 0 else 0.0
    tax = 0.154 * 0.90 * take["T"] * gain
    within = min(take["P"], limit)
    from_x = min(take["P"], b["X"])
    from_r = min(take["P"] - from_x, b["R"])
    from_c = take["P"] - from_x - from_r
    in_x = min(within, from_x)
    in_r = min(within - in_x, from_r)
    in_c = within - in_x - in_r
    tax += in_r * RET_TAX * (0.7 if year <= 10 else 0.6 if year <= 20 else 0.5) + (from_r - in_r) * RET_TAX
    age = 64 + year
    rate = 0.055 if age < 70 else 0.044 if age < 80 else 0.033
    tax += in_c * (0.165 if in_c > LINE else rate) + (from_c - in_c) * 0.165
    b["Tb"] *= (1 - take["T"] / b["T"]) if b["T"] > 0 else 0
    for k in take:
        b[k] -= take[k]
    b["X"], b["R"] = b["X"] - from_x, b["R"] - from_r
    return tax, take

def run(order, show=False):
    b = {"T": 0.4 * TOTAL, "I": 0.1 * TOTAL, "P": 0.5 * TOTAL, "Tb": 0.4 * TOTAL}
    b["X"], b["R"] = 0.10 * b["P"], 0.40 * b["P"]
    total_tax, price = 0.0, 1.0
    for year in range(1, 31):
        need = 0.04 * TOTAL * price
        tax, take = one_year(order, b, need, year)
        total_tax += tax / price
        if show and year in (1, 2, 5, 11):
            print(f"  {year:2d}년차 일반{take['T']/M:5.0f} ISA{take['I']/M:5.0f}"
                  f" 연금{take['P']/M:5.0f} 세금{tax/M:6.1f}")
        for k in ("T", "I", "P"):
            b[k] *= 1.04
        price *= 1.02
    return total_tax / TOTAL

print("단위: 만 원")
for o in ("O1", "O2", "O3", "O4"):
    print(o)
    share = run(o, show=True)
    print(f"  30년 세금 합(오늘 돈) / 시작 총액 = {share:.2%}")
