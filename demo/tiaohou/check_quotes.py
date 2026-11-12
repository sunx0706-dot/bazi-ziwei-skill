"""核对 tiaohou/*.json 中每条引文都能在《穷通宝鉴》底本里逐字找到。"""
import json, sys, pathlib
ref = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/bazi-ziwei-report/references"
src = (ref / "qiongtong_baojian.md").read_text(encoding="utf-8")
bad = 0
for f in sorted((ref / "tiaohou").glob("*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    rules = [r for g in d["shared"].values() for r in g]
    quotes = []
    for m in d["months"]:
        quotes.append((m["name"] + " 常法", m["quote"]))
        rules += m["rules"]
    for r in rules:
        for c in r.get("cites", []):
            quotes.append((r["say"][:16], c["quote"]))
    for where, q in quotes:
        if q not in src:
            bad += 1
            print(f"[未找到] {f.name} · {where}: {q}")
    print(f"{f.name}: {len(quotes)} 条引文，{bad} 条未找到")
sys.exit(1 if bad else 0)
