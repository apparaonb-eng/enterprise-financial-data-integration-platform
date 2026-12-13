"""Platform configuration: sources, field mappings to the canonical schema, FX rates."""
WAREHOUSE_DB = "warehouse.db"
BASE_CURRENCY = "USD"

# Static demo rates -> replace with a live FX API / rates table.
FX_TO_USD = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27}

# Each source: connector type, location, and mapping {canonical_field: source_field}
SOURCES = {
    "bank": {"type": "csv", "path": "sample_data/bank.csv",
             "map": {"txn_id": "txn_id", "date": "date", "amount": "amount",
                     "currency": "currency", "description": "description", "account": "account"}},
    "erp": {"type": "json", "path": "sample_data/erp.json",
            "map": {"txn_id": "id", "date": "posted", "amount": "total",
                    "currency": "ccy", "description": "memo", "account": "ledger"}},
}
