# Enterprise Financial Data Integration Platform

A dependency-free Python ETL base project that consolidates financial data from
multiple systems into one trusted warehouse.

Pipeline: **connectors -> canonical mapping -> validation -> FX normalization -> de-dup -> warehouse -> reconciliation**

| File | Role |
|---|---|
| `config.py` | Sources, field mappings, FX rates |
| `connectors.py` | CSV / JSON connectors (add SQL, SFTP, REST) |
| `transform.py` | Canonical schema, date/currency cleaning, validation, fingerprinting |
| `warehouse.py` | Idempotent load, reject log, run audit (SQLite) |
| `reconcile.py` | Bank vs ERP matching by invoice reference |
| `main.py` | Orchestrates the run and prints the report |

## Run
    python main.py --reset      # fresh run
    python main.py              # re-run: nothing is double-loaded (idempotent)

## Add a new source
Add an entry to `SOURCES` in `config.py` with its field mapping; add a connector class if it is a new type.

## Productionize
Swap SQLite for Postgres/Snowflake, load FX rates from a rates feed, use Decimal for money,
schedule with Airflow/cron, and add auth + encryption for credentials.
