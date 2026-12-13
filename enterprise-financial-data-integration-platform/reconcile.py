"""Cross-system reconciliation: match bank vs ERP by invoice reference (or date+amount)."""
import re


def key(row):
    m = re.search(r"INV-\d+", row["description"])
    return m.group(0) if m else None


def reconcile(c, a="bank", b="erp"):
    def fetch(src):
        return [dict(r) for r in c.execute("SELECT * FROM transactions WHERE source=?", (src,))]
    A, B = fetch(a), fetch(b)
    b_by_key = {key(r): r for r in B if key(r)}
    matched, mismatched, only_a = [], [], []
    seen = set()
    for r in A:
        k = key(r)
        other = b_by_key.get(k) if k else None
        if not other:
            if k: only_a.append(r)
            continue
        seen.add(k)
        if abs(r["amount_base"] - other["amount_base"]) < 0.01:
            matched.append(k)
        else:
            mismatched.append((k, r["amount_base"], other["amount_base"]))
    only_b = [r for r in B if key(r) and key(r) not in seen]
    return {"matched": matched, "amount_mismatch": mismatched,
            f"only_in_{a}": [key(r) for r in only_a], f"only_in_{b}": [key(r) for r in only_b]}
