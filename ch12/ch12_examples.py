# 구성 예시 파일 etf_examples.json 이 스스로 내세운 규칙을 지키는지 다시 검사한다.
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없으면 ch12/out/ 의 출력을 읽는다")
    sys.exit(2)
from ch12_isin import valid  # noqa: E402  (같은 폴더의 재구현)

E = json.loads((Path(os.environ["AIPORT_ROOT"]) / "book4" / "results" / "ko" / "etf_examples.json")
               .read_text(encoding="utf-8"))
groups = {k: v["examples"] for k, v in E["sleeves"].items()}
groups["예금 대체"] = E["cash_alternatives"]["examples"]

print(f"기준일 {E['asof']}, 정렬 규칙 {E['order_rule']}")
print("\n[1] 칸별 검사")
print("  칸        | 개수 | 번호 | 순서 | 총보수 범위(%)")
for name, items in groups.items():
    keys = [(x["issuer"], x["name"]) for x in items]
    ters = [x["ter"] * 100 for x in items]
    span = f"{min(ters):.4f}~{max(ters):.4f}" if ters else "-"
    print(f"  {name:8s} | {len(items):2d}   | {str(all(valid(x['isin']) for x in items)):5s}"
          f"| {str(keys == sorted(keys)):5s}| {span}")

every = [x for items in groups.values() for x in items]
print(f"\n[2] 전체 {len(every)}개: 운용사 {len({x['issuer'] for x in every})}곳")
match = Counter((n, x.get("sleeve_match")) for n, items in groups.items() for x in items)
for (name, kind), count in sorted(match.items()):
    print(f"  {name:8s} {kind:20s} {count}")

print("\n[3] 비어 있는 값(null)의 개수")
for field in ("distribution", "listed_checked_krx"):
    print(f"  {field:20s} {sum(x[field] is None for x in every)}/{len(every)}")
for account in ("irp", "dc", "pension_savings", "isa"):
    print(f"  계좌 {account:15s} {sum(x['accounts'][account] is None for x in every)}/{len(every)}")

print("\n[4] 위험자산 분류")
for risk, count in Counter(x["irp_risk_class"] for x in every).items():
    print(f"  {risk}: {count}")
