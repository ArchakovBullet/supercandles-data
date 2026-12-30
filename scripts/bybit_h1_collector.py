#!/usr/bin/env python3
"""bybit_h1_collector.py — H1 BTC/ETH/SOL, 2 года (правильная пагинация)."""
import os, time, requests
import pandas as pd
from datetime import datetime

BASE = "https://api.bybit.com"
OUT = "/root/finlab/data/bybit"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
INTERVAL = "60"

def collect(symbol):
    now = int(datetime.utcnow().timestamp() * 1000)
    # Инкремент: читать последнюю дату из parquet
    p_file = f'{OUT}/{symbol}_H1.parquet'
    if os.path.exists(p_file):
        df_old = pd.read_parquet(p_file)
        if 'begin' in df_old.columns and len(df_old):
            start = int(df_old['begin'].max().timestamp() * 1000) + 3600_000
        else:
            start = now - 2*365*24*3600*1000
    else:
        start = now - 2*365*24*3600*1000
    all_rows = []
    cur = start
    while cur < now:
        params = {"category": "linear", "symbol": symbol, "interval": INTERVAL, "limit": 1000, "start": cur}
        j = None
        for attempt in range(3):
            try:
                r = requests.get(f"{BASE}/v5/market/kline", params=params, timeout=10)
                j = r.json()
                if j.get("retCode") == 0:
                    break
                print(f"{symbol} retry {attempt+1}: {j.get('retMsg')}")
                time.sleep(5)
            except Exception as e:
                print(f"{symbol} retry {attempt+1}: {e}")
                time.sleep(5)
        if not j or j.get("retCode") != 0:
            print(f"{symbol}: ERROR max retries"); return
        lst = j.get("result", {}).get("list", [])
        if not lst: break
        all_rows.extend(lst)
        print(f"{symbol} chunk {len(all_rows)//1000}: +{len(lst)} rows, newest={pd.to_datetime(int(lst[0][0]), unit='ms')}", flush=True)
        if len(lst) < 1000: break
        newest = int(lst[0][0])
        if newest >= now: break
        cur = newest + 1
        time.sleep(1.0)
    if not all_rows:
        print(f"{symbol}: нет данных"); return
    df = pd.DataFrame(all_rows, columns=["start","open","high","low","close","volume","turnover"])
    for c in ["open","high","low","close","volume","turnover"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["begin"] = pd.to_datetime(df["start"].astype("int64"), unit="ms", utc=True).dt.tz_convert(None)
    df = df.dropna(subset=["begin","close"]).drop_duplicates(subset=["begin"]).sort_values("begin").reset_index(drop=True)
    path = os.path.join(OUT, f"{symbol}_H1.parquet")
    df_out = df[["begin","open","high","low","close","volume"]]
    if os.path.exists(path):
        df_old = pd.read_parquet(path)
        df_out = pd.concat([df_old, df_out]).drop_duplicates(subset=["begin"]).sort_values("begin").reset_index(drop=True)
    df_out.to_parquet(path, index=False)
    print(f"{symbol} H1: {len(df_out)} строк -> {path} (first: {df_out['begin'].iloc[0]}, last: {df_out['begin'].iloc[-1]})")

def main():
    os.makedirs(OUT, exist_ok=True)
    for sym in SYMBOLS:
        try:
            collect(sym)
            time.sleep(2.0)
        except Exception as e:
            print(f"{sym}: ОШИБКА {type(e).__name__}: {e}")

if __name__ == "__main__":
    main()
