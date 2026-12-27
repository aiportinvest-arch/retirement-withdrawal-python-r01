"""16장 (a) 목적별 위험지도를 사다리 위에 놓는다. 표준 라이브러리. 금액·충격·한도는 모두 가정."""
import sys

sys.stdout.reconfigure(encoding="utf-8")
# 사다리: 미국 주식, 한국 주식, 국내 채권, 예금
LADDER = {"R0": (0, 0, 0, 1), "M1": (.15, .05, .60, .20), "M2": (.25, .10, .55, .10),
          "M3": (.35, .15, .50, 0), "M4": (.50, .20, .30, 0), "M5": (.70, .30, 0, 0)}
SHOCK = (-0.40, -0.45, 0.05, 0.02)          # 가정한 나쁜 한 해
BOOK = [  # 층, 금액(억 원), 단, 층에서 견딜 수 있는 손실(가정)
    ("부모 생활비 예금", 6, "R0", 0.00),
    ("부모 생활비 운용", 30, "M2", 0.15),
    ("다음 세대 몫", 40, "M5", 0.45),
    ("가족 사업 지분", 24, None, 0.60),
]
BUSINESS_SHOCK = -0.50
YEARLY_SPEND = 0.8                            # 한 해 생활비(억 원)


def loss(rung):
    return sum(w * s for w, s in zip(LADDER[rung], SHOCK))


print("[사다리] 가정한 충격 한 해의 손익")
for rung in LADDER:
    print(f"  {rung}  {loss(rung):+7.1%}")

print("\n[대차대조표] 층 / 금액 / 단 / 손익 / 한도 / 판정")
total, hit = 0, 0.0
for name, amount, rung, budget in BOOK:
    move = loss(rung) if rung else BUSINESS_SHOCK
    total += amount
    hit += amount * move
    ok = "안" if -move <= budget else "넘음"
    print(f"  {name}  {amount:3d}억  {rung or '-':3s} {move:+7.1%}  {budget:.0%}  {ok}")
print(f"  합계 {total}억, 충격 한 해 {hit:+.1f}억 ({hit / total:+.1%})")

cash = BOOK[0][1]
print(f"\n[유동성] 예금 {cash}억 / 연 생활비 {YEARLY_SPEND}억 = {cash / YEARLY_SPEND:.1f}년치"
      f" (36개월 기준 {'충족' if cash >= 3 * YEARLY_SPEND else '부족'})")

print("\n[바꿔 보기] 다음 세대 몫 M5 -> M4, 부모 운용 M2 -> M3")
for name, amount, rung, new, budget in (("다음 세대 몫", 40, "M5", "M4", 0.45), ("부모 생활비 운용", 30, "M2", "M3", 0.15)):
    print(f"  {name}: {loss(rung):+.1%} -> {loss(new):+.1%}, 손익 {amount * (loss(new) - loss(rung)):+.2f}억,"
          f" 한도 {budget:.0%} {'안' if -loss(new) <= budget else '넘음'}")
