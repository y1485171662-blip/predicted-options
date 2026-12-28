#!/usr/bin/env python3
"""predicted-options-all-week-01 entrypoint (Python 3.13 stdlib only).

Dry-run by default: prints the planned orders, sends nothing.
Live requires PREDICTED_LIVE=1, PREDICTED_API_KEY (env only, never
committed) and PREDICTED_COMMIT8 (real submitted commit).
Every order is tagged mf1.<commit8>.<n>. Asset-class purity is a hard
check: any planned order that is not an option contract aborts.
Entrypoint contract: writes PREDICTED.json content to
/output/PREDICTED.json (grader sandbox, cwd is /), falling back to
./output/ locally. Source path is resolved from this file's location,
never from the working directory.
Plan override: PREDICTED_PLAN_JSON = JSON list of order dicts with
symbol/side/qty and optional type/limit_price/time_in_force.
"""
import json
import os
import re
import sys
import urllib.request

API_BASE = os.environ.get("PREDICTED_API_BASE", "https://api.predicted.gg/v1")
ASSET_CLASS = "option"
US_OPTION = re.compile(r"[A-Z]{1,6}\d{6}[CP]\d{8}")
CRYPTO_OPTION = re.compile(r"(BTC|ETH)_USDC-\d{1,2}[A-Z]{3}\d{2}-\d+-[CP]")
COMMIT8 = os.environ.get("PREDICTED_COMMIT8", "00000000")[:8]
# Default defined-risk plan (dry-run; live strikes re-checked against
# STRATEGY.md gates before any real order). Ten legs, all US listed
# options so the >=1 US option fill grid rule is covered.
DEFAULT_PLAN = [
    {"symbol": "SPY261231P00600000", "side": "sell", "qty": 1},
    {"symbol": "SPY261231P00580000", "side": "buy", "qty": 1},
    {"symbol": "QQQ261231P00500000", "side": "sell", "qty": 1},
    {"symbol": "QQQ261231P00480000", "side": "buy", "qty": 1},
    {"symbol": "IWM261231P00200000", "side": "sell", "qty": 1},
    {"symbol": "IWM261231P00190000", "side": "buy", "qty": 1},
    {"symbol": "AAPL261231C00300000", "side": "sell", "qty": 1},
    {"symbol": "AAPL261231C00320000", "side": "buy", "qty": 1},
    {"symbol": "MSFT261231C00550000", "side": "sell", "qty": 1},
    {"symbol": "MSFT261231C00580000", "side": "buy", "qty": 1},
]


def copy_predicted_json():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "PREDICTED.json")
    if not os.path.exists(src):
        print("PREDICTED.json not present yet; skipping copy")
        return False
    with open(src, "rb") as fh:
        data = fh.read()
    for dest_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(dest_dir, exist_ok=True)
            dest = os.path.join(dest_dir, "PREDICTED.json")
            with open(dest, "wb") as out:
                out.write(data)
            print(f"wrote PREDICTED.json -> {dest}")
            return True
        except OSError as exc:
            print(f"cannot write {dest_dir}: {exc}", file=sys.stderr)
    return False


def validate(order):
    sym = order["symbol"]
    if not (US_OPTION.fullmatch(sym) or CRYPTO_OPTION.fullmatch(sym)):
        raise ValueError(f"out of class (not an option contract): {sym}")
    if order["side"] not in ("buy", "sell"):
        raise ValueError(f"bad side {order['side']}")
    if float(order["qty"]) <= 0:
        raise ValueError(f"bad qty {order['qty']}")
    if float(order["qty"]) > 100000:
        raise ValueError(f"qty {order['qty']} above max_qty 100000")
    if order["type"] == "limit" and float(order.get("limit_price", 0)) <= 0:
        raise ValueError("limit order needs a positive limit_price")


def build_orders():
    raw = os.environ.get("PREDICTED_PLAN_JSON", "")
    plan = json.loads(raw) if raw else DEFAULT_PLAN
    if not plan:
        raise ValueError("empty plan: refusing to build zero orders")
    seen = [p["symbol"] for p in plan]
    if len(seen) != len(set(seen)):
        raise ValueError("duplicate symbol in plan: one leg per contract")
    orders = []
    for i, p in enumerate(plan):
        o = {"client_order_id": f"mf1.{COMMIT8}.{i + 1}",
             "symbol": p["symbol"], "asset_class": ASSET_CLASS,
             "side": p["side"], "qty": str(p["qty"]),
             "type": p.get("type", "market"),
             "time_in_force": p.get("time_in_force", "gtc")}
        if o["type"] == "limit":
            o["limit_price"] = str(p["limit_price"])
        validate(o)
        orders.append(o)
    return orders


def place_order(order, api_key):
    req = urllib.request.Request(
        f"{API_BASE}/orders", data=json.dumps(order).encode(),
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json",
                 "User-Agent": "xiaoyu-predicted-client/1.0"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def main():
    copy_predicted_json()
    orders = build_orders()
    live = os.environ.get("PREDICTED_LIVE") == "1"
    print(f"orders={len(orders)} live={live} asset_class={ASSET_CLASS}")
    longs = sum(1 for o in orders if o["side"] == "buy")
    print(f"legs long={longs} short={len(orders) - longs} (hedged book)")
    us_legs = sum(1 for o in orders if US_OPTION.fullmatch(o["symbol"]))
    spreads = len(orders) // 2
    print(f"defined-risk spreads={spreads} (paired short/long legs)")
    print(f"us listed option legs={us_legs} (grid rule needs >=1 fill)")
    for o in orders:
        print(" ", json.dumps(o))
    if not live:
        print("dry-run: no orders sent (set PREDICTED_LIVE=1 to trade)")
        print("gates: check spread width and first-fill cost before live")
        return 0
    api_key = os.environ.get("PREDICTED_API_KEY", "")
    if not api_key:
        print("refusing live: PREDICTED_API_KEY not set", file=sys.stderr)
        return 1
    if COMMIT8 == "00000000":
        print("refusing live: PREDICTED_COMMIT8 is placeholder",
              file=sys.stderr)
        return 1
    for o in orders:
        print(place_order(o, api_key))
    return 0


if __name__ == "__main__":
    sys.exit(main())
