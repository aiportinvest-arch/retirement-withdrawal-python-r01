# 종목번호 검사 숫자, 정렬 순서, 총보수의 누적 효과를 표준 라이브러리로 다시 만든다. 상품과 코드는 가상이다.
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")


def check_digit(body):
    """ISIN 앞 11자리 -> 검사 숫자 1자리. 글자는 10~35 로 바꾸고, 오른쪽부터 한 칸 걸러 두 배."""
    digits = "".join(str(int(ch, 36)) for ch in body)
    total = 0
    for pos, ch in enumerate(reversed(digits)):
        n = int(ch) * (2 if pos % 2 == 0 else 1)
        total += n // 10 + n % 10
    return str((10 - total % 10) % 10)


def isin(code):
    body = "KR7" + code + "00"
    return body + check_digit(body)


def valid(full):
    return len(full) == 12 and check_digit(full[:11]) == full[11]


def demo():
    print("[1] 가상 단축코드 -> 12자리 종목번호")
    for code in ("999990", "999980", "0099Z0"):
        print(f"  {code} -> {isin(code)}  검사 통과: {valid(isin(code))}")

    good = isin("999990")
    typo = good[:6] + str((int(good[6]) + 1) % 10) + good[7:]
    swap = good[:7] + good[8] + good[7] + good[9:]
    print(f"  한 자리 오타 {typo}: {valid(typo)}")
    print(f"  두 자리 바뀜 {swap}: {valid(swap)}")

    print("\n[2] 운용사 이름 유니코드 순서 (가상 상품)")
    items = [("하늘자산운용", "하늘 200"), ("AB자산운용", "AB 200"), ("가람자산운용", "가람 200"),
             ("ZZ-Trust", "ZZ 200"), ("가람자산운용", "가람 100")]
    for issuer, name in sorted(items):
        print(f"  {issuer:8s} {name}")

    print("\n[3] 총보수만 다르고 지수 수익률이 같을 때 (연 4% 가정, 원금 1)")
    print("  총보수    | 10년    | 30년    | 30년 차이")
    base = (1.04 - 0.000047) ** 30
    for ter in (0.000047, 0.000450, 0.000700, 0.001500, 0.005000):
        ten, thirty = (1.04 - ter) ** 10, (1.04 - ter) ** 30
        print(f"  {ter:8.4%} | {ten:.4f}배 | {thirty:.4f}배 | {thirty / base - 1:+.2%}")


if __name__ == "__main__":
    demo()
