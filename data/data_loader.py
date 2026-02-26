import requests
import pandas as pd

def get_order_book(symbol="BTCUSDT", limit=20):
    url = "https://fapi.binance.com/fapi/v1/depth"
    params = {"symbol": symbol, "limit": limit}
    r = requests.get(url, params=params)
    data = r.json()
    
    bids = pd.DataFrame(data["bids"], columns=["price", "qty"], dtype=float)
    asks = pd.DataFrame(data["asks"], columns=["price", "qty"], dtype=float)
    mid = (bids["price"].iloc[0] + asks["price"].iloc[0]) / 2
    
    return bids, asks, mid

def get_recent_trades(symbol="BTCUSDT", limit=500):
    url = "https://fapi.binance.com/fapi/v1/aggTrades"
    params = {"symbol": symbol, "limit": limit}
    r = requests.get(url, params=params)
    data = r.json()
    
    df = pd.DataFrame(data)
    df = df.rename(columns={"p": "price", "q": "qty", "T": "timestamp", "m": "maker"})
    df[["price", "qty"]] = df[["price", "qty"]].astype(float)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    
    return df

if __name__ == "__main__":
    bids, asks = get_order_book()
    trades = get_recent_trades()
    
    print("--- Order Book ---")
    print("Bids:\n", bids.head())
    print("Asks:\n", asks.head())
    print("\n--- Recent Trades ---")
    print(trades[["timestamp", "price", "qty"]].head())
