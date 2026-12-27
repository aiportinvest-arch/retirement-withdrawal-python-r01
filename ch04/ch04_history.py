"""4장 (a): 한 줄의 역사에서 돈을 꺼내는 계산을 표준 라이브러리로 다시 쓴다. 수익률은 가상."""
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True


def walk(growth, w0, rule, pi=0.03):
    """해마다 (연초 잔고, 꺼낸 실질 금액, 연말 잔고). rule: 'real' 또는 'nominal'."""
    money, price, rows = 1.0, 1.0, []
    for g in growth:
        want = w0 if rule == "real" else w0 / price
        got = min(want, money)
        rows.append((money, got, (money - got) * g))
        if got < want - 1e-12:
            return rows, True
        money, price = (money - got) * g, price * (1 + pi)
    return rows, False


def highest_rate(growth, rule):
    low, high = 0.0, 0.20
    while high - low > 1e-5:
        mid = 0.5 * (low + high)
        low, high = (low, mid) if walk(growth, mid, rule)[1] else (mid, high)
    return low


bad_first = [0.80, 0.90, 1.02] + [1.06] * 27        # 가상: 처음 세 해가 나쁘다
bad_last = bad_first[::-1]                            # 같은 수익률, 순서만 뒤집음

print("[1] 30개 수익률은 같고 순서만 다를 때")
for name, seq in (("나쁜 해가 앞", bad_first), ("나쁜 해가 뒤", bad_last)):
    total = 1.0
    for g in seq:
        total *= g
    print(f"  {name}: 누적 {total:.3f}배  끝 잔고 {walk(seq, 0.04, 'real')[0][-1][2]:.3f}  최대 인출률 {highest_rate(seq, 'real'):.2%}")

print("[2] 명목 고정(물가 연 3% 가상)")
rows = walk(bad_first, 0.04, "nominal")[0]
print("  실질 인출액: " + "  ".join(f"{y}년차 {rows[y - 1][1] / 0.04:.1%}" for y in (1, 10, 20, 30)))
print(f"  최대 인출률: 물가 연동 {highest_rate(bad_first, 'real'):.2%}  명목 고정 {highest_rate(bad_first, 'nominal'):.2%}")
