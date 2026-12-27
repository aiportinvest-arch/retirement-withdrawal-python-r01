"""2장: 실제 순서를 따라가는 월별 지수를 표준 라이브러리로 만든다(가상 수익률)."""
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
SHARE = {"M2": (.25, .10), "M3": (.35, .15), "M4": (.50, .20),
         "M5": (.70, .30), "R0": (0, 0)}            # (해외, 국내)


def rung_of(path, left):
    if path in ("R0", "G0"):
        return {"R0": "R0", "G0": "M5"}[path]
    if path == "G1":
        return "M2" if left <= 5 else "M3" if left <= 10 else "M4"
    table = {5: "M5", 4: "M4", 3: "M4", 2: "M3", 1: "M3"}     # G2
    return "M5" if left > 5 else table.get(left, "M2")


def month_return(m):
    crash, up = 106 <= m < 123, 123 <= m < 150      # 은퇴 = 120번째 달
    us = -.035 if crash else .022 if up else .006
    kr = -.042 if crash else .026 if up else .006
    return us, kr, .0025                            # 해외, 국내, 안전


def run(path, shift=0):
    value, peak, mdd = 1.0, 1.0, 0.0
    for m in range(180):
        if m % 12 == 0:                             # 해마다 비중을 다시 맞춘다
            rung = rung_of(path, max((120 - m + 11) // 12, 0))
            u, k = SHARE[rung]
            hold = [value * u, value * k, value * (1 - u - k)]
        rates = month_return(m - shift)
        if path == "R0":
            rates = (0, 0, 0)
        hold = [h * (1 + r) for h, r in zip(hold, rates)]
        value = sum(hold)
        peak = max(peak, value)
        mdd = min(mdd, value / peak - 1)
        if m == 119:
            at_retire = value
    return mdd, at_retire, value


for label, shift in (("폭락이 은퇴 직전", 0), ("폭락을 24개월 뒤로", 24)):
    print(f"[{label}]\n경로  최대낙폭  은퇴시점   끝값")
    for path in ("G0", "G2", "G1", "R0"):
        mdd, mid, end = run(path, shift)
        print(f"{path:<4} {mdd:8.1%} {mid:8.3f} {end:7.3f}")
