# 사전식 목적 서열과 '두 표본 중 나쁜 쪽'을 직접 다시 쓴다. 아래 지표 값은 가상이다.
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

# (지표, 방향: +1 클수록 좋음, -1 작을수록 좋음) — 앞에서부터 본다
RANK = (("p_min", +1), ("mean_shortfall", -1), ("p_depleted_surv", -1), ("bequest_p50", +1))


def better(x, y, tie):
    """x 가 나으면 (1, 단계), y 가 나으면 (-1, 단계), 끝까지 동률이면 (0, None)."""
    for level, (name, sign) in enumerate(RANK, 1):
        gap = sign * (x[name] - y[name])
        if gap > tie:
            return 1, level
        if gap < -tie:
            return -1, level
    return 0, None


def rank(table, tie):
    wins = dict.fromkeys(table, 0)
    detail = []
    names = list(table)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            sign, level = better(table[a], table[b], tie)
            if sign:
                wins[a if sign > 0 else b] += 1
            detail.append((a, b, {1: a, -1: b, 0: "동률"}[sign], level))
    return sorted(names, key=lambda n: -wins[n]), detail


def worst_of(s1, s2):
    bigger_is_bad = {"mean_shortfall", "p_depleted_surv"}
    return {k: (max if k in bigger_is_bad else min)(s1[k], s2[k]) for k in s1}


def demo():
    first = {"X": {"p_min": .620, "mean_shortfall": .40, "p_depleted_surv": .36, "bequest_p50": 2.0},
             "Y": {"p_min": .6208, "mean_shortfall": .43, "p_depleted_surv": .33, "bequest_p50": 5.0},
             "Z": {"p_min": .580, "mean_shortfall": .38, "p_depleted_surv": .41, "bequest_p50": 9.0}}
    second = {"X": {"p_min": .600, "mean_shortfall": .41, "p_depleted_surv": .39, "bequest_p50": 1.5},
              "Y": {"p_min": .640, "mean_shortfall": .42, "p_depleted_surv": .31, "bequest_p50": 4.0},
              "Z": {"p_min": .590, "mean_shortfall": .39, "p_depleted_surv": .40, "bequest_p50": 8.0}}
    judged = {name: worst_of(first[name], second[name]) for name in first}

    print("[1] 지표마다 더 나쁜 쪽을 모은 판정 표본")
    for name, k in judged.items():
        print("  " + name + ": " + ", ".join(f"{m} {v:.4f}" for m, v in k.items()))

    print("\n[2] 첫 표본만 볼 때와 판정 표본")
    for label, table in (("첫 표본", first), ("판정", judged)):
        order, detail = rank(table, 1e-3)
        print(f"  {label}: 순서 {' > '.join(order)}")
        for a, b, win, level in detail:
            print(f"     {a} 대 {b}: {win} ({level}단계에서 갈림)")

    print("\n[3] 동률 폭을 바꾸면 (첫 표본)")
    for tie in (0.0, 1e-3, 1e-2, 5e-2):
        order, detail = rank(first, tie)
        print(f"  폭 {tie:.3f}: {' > '.join(order)} / X-Y 는 {detail[0][2]} ({detail[0][3]}단계)")


if __name__ == "__main__":
    demo()
