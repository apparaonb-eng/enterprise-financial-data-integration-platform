"""Run the pipeline: extract -> transform/validate -> load -> reconcile -> report."""
import argparse
import json

import warehouse
from config import BASE_CURRENCY, SOURCES
from connectors import get_connector
from reconcile import reconcile
from transform import fingerprint, to_canonical


def run_pipeline():
    c = warehouse.connect()
    c.execute("DELETE FROM rejects")   # reject log reflects the latest run only
    for name, cfg in SOURCES.items():
        read = loaded = dups = rejected = 0
        for raw in get_connector(cfg).read():
            read += 1
            try:
                row = to_canonical(raw, name, cfg["map"])
            except (ValueError, TypeError, AttributeError) as e:
                rejected += 1
                c.execute("INSERT INTO rejects VALUES(?,?,?)", (name, json.dumps(raw), str(e)))
                continue
            if warehouse.load(c, fingerprint(row), row):
                loaded += 1
            else:
                dups += 1
        c.execute("INSERT INTO runs(source,read,loaded,duplicates,rejected) VALUES(?,?,?,?,?)",
                  (name, read, loaded, dups, rejected))
        print(f"[{name:<5}] read={read} loaded={loaded} duplicates={dups} rejected={rejected}")
    c.commit()
    return c


def report(c):
    print(f"\n=== Balance by account ({BASE_CURRENCY}) ===")
    for r in c.execute("SELECT source, account, ROUND(SUM(amount_base),2) t, COUNT(*) n "
                       "FROM transactions GROUP BY source, account"):
        print(f"  {r['source']:<5} {r['account']:<4} {r['t']:>10}  ({r['n']} txns)")
    print("\n=== Rejected rows ===")
    for r in c.execute("SELECT * FROM rejects"):
        print(f"  [{r['source']}] {r['reason']}: {r['raw']}")
    print("\n=== Reconciliation: bank vs erp ===")
    for k, v in reconcile(c).items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Enterprise Financial Data Integration Platform")
    ap.add_argument("--reset", action="store_true", help="delete the warehouse first")
    a = ap.parse_args()
    if a.reset:
        import os
        from config import WAREHOUSE_DB
        if os.path.exists(WAREHOUSE_DB): os.remove(WAREHOUSE_DB)
    conn = run_pipeline()
    report(conn)
