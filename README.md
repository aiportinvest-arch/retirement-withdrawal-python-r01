# 은퇴 자금, 증거만큼만 꺼내 써라 — 파이썬 코드판 (퇴직연금 시리즈 1권)의 코드

지은이 Jason Lee. 책에 실린 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 은퇴가 다가오면 주식을 줄여야 하나 | ch01_engine.py, ch01_ladder.py |
| `ch02/` | 2장 은퇴 직전에 폭락이 오면 | ch02_engine.py, ch02_toy.py |
| `ch03/` | 3장 생활비 몇 년치를 예금에 두면 편해지나 | ch03_engine.py, ch03_toy.py |
| `ch04/` | 4장 4% 규칙은 한국에서도 통하나 | ch04_boot.py, ch04_check.py, ch04_history.py |
| `ch05/` | 5장 시장이 나쁠 때 덜 쓰면 더 쓸 수 있나 | ch05_calib.py, ch05_ratchet.py, ch05_rules.py |
| `ch06/` | 6장 몇 살까지 계획해야 하나 | ch06_check.py, ch06_life.py, ch06_weight.py |
| `ch07/` | 7장 은퇴 후에도 주식을 들고 있어야 하나 | ch07_engine_check.py, ch07_rungs.py, ch07_scan.py |
| `ch08/` | 8장 국민연금을 언제부터 받을까 | ch08_breakeven.py, ch08_engine_check.py, ch08_scan.py |
| `ch09/` | 9장 어느 계좌에서 먼저 꺼낼까 | ch09_engine_check.py, ch09_orders.py, ch09_scan.py |
| `ch10/` | 10장 모자랄 것 같으면 무엇을 바꿔야 하나 | ch10_funded.py, ch10_grid.py |
| `ch11/` | 11장 세 가지 은퇴 정책, 무엇으로 고르나 | ch11_default.py, ch11_order.py, ch11_results.py |
| `ch12/` | 12장 은퇴 계좌에는 어떤 ETF를 담나 | ch12_examples.py, ch12_isin.py, ch12_sleeve.py |
| `ch13/` | 13장 단을 바꾸는 해와 생활비를 꺼내는 날 | ch13_check.py, ch13_staged.py |
| `ch14/` | 14장 남길 돈을 정하면 시작 인출률이 바뀐다 | ch14_bequest.py, ch14_check.py |
| `ch15/` | 15장 생활비 통장과 다음 세대 통장 | ch15_check.py, ch15_family.py |
| `ch16/` | 16장 가족의 문서: 실험이 없는 장 | ch16_ladder.py, ch16_riskmap.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상. 일부 스크립트는 numpy, pandas 를 씁니다.

```
python -B ch01/ch01_engine.py
```

- 가상 자료를 쓰는 스크립트는 표준 라이브러리만으로 돕니다.
- 실험 코드나 결과 파일을 읽는 스크립트는 환경변수 `AIPORT_ROOT` 가 필요합니다. 이 저장소에는 실험 엔진, 수집·가공 코드, 사이트 소스, 자료가 들어 있지 않습니다. 변수가 없으면 안내를 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
