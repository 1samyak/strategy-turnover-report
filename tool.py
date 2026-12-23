"""Compute portfolio weight-based turnover and configurable simulated trading-cost drag."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone


def dec(value, field, *, minimum=None, strict=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{field}: expected decimal")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field}: expected finite decimal") from None
    if not n.is_finite():
        raise ValueError(f"{field}: expected finite decimal")
    if minimum is not None and (n <= minimum if strict else n < minimum):
        raise ValueError(f"{field}: out of range")
    return n


def ts(value):
    try:
        d = datetime.fromisoformat(value[:-1] + "+00:00" if isinstance(value, str) and value.endswith("Z") else value)
        if d.tzinfo is None or d.utcoffset() is None:
            raise ValueError
        return d.astimezone(timezone.utc)
    except (TypeError, ValueError):
        raise ValueError("timestamp must be ISO-8601 with explicit timezone") from None


def side(value):
    if value not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    return 1 if value == "BUY" else -1


def nonempty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: expected nonempty string")
    return value

def analyze(payload):
    tolerance=dec(payload.get("weight_tolerance","0.000001"),"weight_tolerance",minimum=0)
    cost=dec(payload.get("cost_bps",0),"cost_bps",minimum=0)
    rows=[];seen=set();prev=None
    for x in payload["rebalance"]:
        t=ts(x["timestamp"])
        if t in seen or (rows and t<=ts(rows[-1]["timestamp"])):raise ValueError("rebalance timestamps strictly increasing")
        seen.add(t)
        if not isinstance(x["before"],dict) or not isinstance(x["after"],dict):raise ValueError("weights must be map")
        before={nonempty(k,"symbol"):dec(v,"weight",minimum=0) for k,v in x["before"].items()}
        after={nonempty(k,"symbol"):dec(v,"weight",minimum=0) for k,v in x["after"].items()}
        if abs(sum(before.values(),Decimal(0))-1)>tolerance or abs(sum(after.values(),Decimal(0))-1)>tolerance:
            raise ValueError("before and target weights must each sum to 1 including cash")
        nav=dec(x["nav"],"nav",minimum=0,strict=True)
        detail=[]
        for sym in sorted(before.keys()|after.keys()):
            delta=after.get(sym,Decimal(0))-before.get(sym,Decimal(0))
            detail.append({"symbol":sym,"delta_weight":delta,"delta_notional":delta*nav,
                           "is_cash":sym=="CASH"})
        risky=[r for r in detail if not r["is_cash"]]
        buys=sum((r["delta_weight"] for r in risky if r["delta_weight"]>0),Decimal(0))
        sells=sum((-r["delta_weight"] for r in risky if r["delta_weight"]<0),Decimal(0))
        cash_inclusive=sum((abs(r["delta_weight"]) for r in detail),Decimal(0))/2
        traded=buys+sells
        rows.append({"timestamp":t.isoformat(),"buy_weight":buys,"sell_weight":sells,
                     "cash_inclusive_one_way_turnover":cash_inclusive,"gross_traded_weight":traded,
                     "gross_traded_notional":traded*nav,"estimated_cost":traded*nav*cost/10000,"changes":detail})
    return {"rebalance":rows,"total_estimated_cost":sum((r["estimated_cost"] for r in rows),Decimal(0))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to a JSON input file")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            payload = json.load(f, parse_float=Decimal)
        print(json.dumps(analyze(payload), indent=2, default=str, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
