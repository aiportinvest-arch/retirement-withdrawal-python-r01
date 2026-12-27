"""6장 (b'): 같은 시장, 같은 인출에 생명표만 갈아 끼우면 무엇이 바뀌나."""
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없으면 ch06/out/ 의 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "book4" / "experiments"))
import numpy as np
import engine as E

tables = E.life_tables()
cohort = E.projected_tables(tables)
rows = E.load_samples()["usd"]
paths = E.make_paths(rows, E.N_PATHS, E.PRE_YEARS + E.MAX_AGE - 55 + 1, E.SEED + 1, keep_month=False)
saved = json.loads((ROOT / "book4" / "results" / "ko" / "ch06" / "results.json").read_text(encoding="utf-8"))["sensitivity"]
for age in (55, 65):
    base = {m: E.survival_mort(tables, m, age) for m in ("u", "j")}
    proj = {k: cohort(k, age) for k in ("u", "m", "f")}
    base.update({m + " 장래": E.survival_mort(proj, m, age) for m in ("u", "j")})
    res = E.draw(paths, age, "M3", "W2", 0.04, base["u"])           # W2 는 생명표를 인출액에 쓰지 않는다
    d, Y = res["d"], res["Y"]
    dry = d[d < Y]
    print(f"[{age}세 은퇴, 달러, M3, W2 4%] 고갈 경로 {len(dry):,}/{len(d):,}개, 고갈 나이 가운데값 {age + int(np.median(dry))}세")
    print("  고갈 나이 분포(경로 비율): " + "  ".join(f"{a}세까지 {np.mean(d < a - age):.1%}" for a in (75, 85, 95, 110)))
    for name, S in base.items():
        weight = np.r_[S[:Y], 0.0][d]                             # 그 고갈 해에 살아 있을 확률
        line = f"  {name:<6} 생존 가중 고갈 {weight.mean():6.2%}"
        key = f"usd|{age}|{name.split()[0]}|W2|0.040|M3"
        if "장래" in name:
            line += f"  (저장값 {saved[key]['p_depleted_surv']:.2%})"
        print(line)
    k = np.minimum(dry, Y - 1)
    print(f"  고갈 경로의 평균 무게: 남녀 통합 {base['u'][k].mean():.3f} -> 장래 {base['u 장래'][k].mean():.3f}")
