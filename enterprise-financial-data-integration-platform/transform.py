"""Map -> clean -> validate -> normalize currency. Bad rows go to a reject list with a reason."""
import hashlib
from datetime import datetime

from config import BASE_CURRENCY, FX_TO_USD

DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y")


def parse_date(s):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"bad date '{s}'")


def to_canonical(raw: dict, source: str, mapping: dict) -> dict:
    row = {canon: raw.get(src) for canon, src in mapping.items()}
    if any(v in (None, "") for v in row.values()):
        raise ValueError("missing field")
    ccy = row["currency"].strip().upper()
    if ccy not in FX_TO_USD:
        raise ValueError(f"unknown currency {ccy}")
    amount = round(float(row["amount"]), 2)          # raises ValueError if corrupt
    return {
        "source": source,
        "txn_id": row["txn_id"].strip(),
        "date": parse_date(row["date"]),
        "amount": amount,
        "currency": ccy,
        "amount_base": round(amount * FX_TO_USD[ccy], 2),
        "description": row["description"].strip(),
        "account": row["account"].strip(),
    }


def fingerprint(r: dict) -> str:
    """Identity used for de-duplication."""
    key = f"{r['source']}|{r['txn_id']}|{r['date']}|{r['amount']}|{r['currency']}"
    return hashlib.sha1(key.encode()).hexdigest()
