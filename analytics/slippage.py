import requests
import pandas as pd
import numpy as np
from data.data_loader import get_order_book


def simulate_market_order(levels, notional_usd, side="buy"):
    """Walk the book and calculate average fill price for a given notional."""
    remaining = notional_usd
    total_cost = 0
    total_qty = 0

    for _, row in levels.iterrows():
        level_value = row["price"] * row["qty"]
        if remaining <= 0:
            break
        fill_value = min(remaining, level_value)
        fill_qty = fill_value / row["price"]
        total_cost += fill_qty * row["price"]
        total_qty += fill_qty
        remaining -= fill_value

    if total_qty == 0:
        return None
    return total_cost / total_qty  # VWAP fill price

def calculate_slippage(notional_sizes, symbol="BTCUSDT"):
    bids, asks, mid = get_order_book(symbol, limit=20)
    results = []

    for notional in notional_sizes:
        buy_vwap = simulate_market_order(asks, notional, side="buy")
        sell_vwap = simulate_market_order(bids, notional, side="sell")

        buy_slip = (buy_vwap - mid) / mid * 10000 if buy_vwap else None  # bps
        sell_slip = (mid - sell_vwap) / mid * 10000 if sell_vwap else None

        results.append({
            "notional_usd": notional,
            "mid": mid,
            "buy_vwap": buy_vwap,
            "sell_vwap": sell_vwap,
            "buy_slippage_bps": round(buy_slip, 4) if buy_slip else None,
            "sell_slippage_bps": round(sell_slip, 4) if sell_slip else None,
        })

    return pd.DataFrame(results)

if __name__ == "__main__":
    notional_sizes = [1_000, 10_000, 50_000, 100_000, 500_000]
    df = calculate_slippage(notional_sizes)
    print(df.to_string(index=False))