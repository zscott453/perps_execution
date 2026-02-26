import requests
import pandas as pd
import numpy as np
from data.data_loader import get_order_book, get_recent_trades


def order_book_skew(bids, asks):
    bid_liquidity = (bids["price"] * bids["qty"]).sum()
    ask_liquidity = (asks["price"] * asks["qty"]).sum()
    skew = (bid_liquidity - ask_liquidity) / (bid_liquidity + ask_liquidity)
    return round(skew, 4), round(bid_liquidity, 2), round(ask_liquidity, 2)

def order_flow_imbalance(trades):
    # maker=False means buyer was aggressor, maker=True means seller was aggressor
    trades["signed_qty"] = trades.apply(
        lambda r: r["qty"] if not r["maker"] else -r["qty"], axis=1
    )
    ofi = trades["signed_qty"].sum()
    total = trades["qty"].sum()
    ofi_normalised = ofi / total  # -1 to +1
    return round(ofi, 4), round(ofi_normalised, 4)

if __name__ == "__main__":
    bids, asks, mid = get_order_book()
    trades = get_recent_trades()

    skew, bid_liq, ask_liq = order_book_skew(bids, asks)
    ofi, ofi_norm = order_flow_imbalance(trades)

    print(f"Mid Price:        ${mid:,.2f}")
    print(f"Bid Liquidity:    ${bid_liq:,.2f}")
    print(f"Ask Liquidity:    ${ask_liq:,.2f}")
    print(f"OB Skew:          {skew} (-1=ask heavy, +1=bid heavy)")
    print(f"OFI (raw):        {ofi:.2f} BTC")
    print(f"OFI (normalised): {ofi_norm} (-1=sell pressure, +1=buy pressure)")