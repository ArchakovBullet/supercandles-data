#!/usr/bin/env python3
"""bybit_oi_collector.py — сбор Open Interest (BTC/ETH/SOL, linear perp, H1)."""
import os, time
import requests
import pandas as pd

BASE = "https://api.bybit.com"
OUT = "/root/finlab/data/bybit"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
INTERVAL = "1h"
PAGES = 5  # 5 * 200 = до 1000 строк за запуск
TIME_COLS = ["timestamp", "ts", "createdAtTime"]

def fetch_oi(symbol):
    rows, cursor = [], ""
    for _ in range(PAGES):
        params = {"category": "linear", "symbol": symbol,
                  "intervalTime": INTERVAL, "limit": 200}
        if cursor:
            params["cursor"] = cursor
        r = requests.get(f"{BASE}/v5/market/open-interest", params=params, timeout=15)
        r.raise_for_status()
        res = r.json().get("result") or {}
        lst = res.get("list") or []
        if not lst:
            break
        rows.extend(lst)
        cursor = res.get("nextPageCursor") or ""
        if not cursor:
            break
        time.sleep(0.3)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    tcol = next((c for c in TIME_COLS if c in df.columns), None)
    if tcol is None:
        raise KeyError(f"не найдена колонка времени; есть: {list(df.columns)}")
    df["ts"] = pd.to_numeric(df[tcol], errors="coerce")
    df["openInterest"] = pd.to_numeric(df["openInterest"], errors="coerce")
    return df[["ts", "openInterest"]].dropna()

def to_datetime(df):
    """ts: epoch-мс -> datetime; если уже datetime — не трогаем."""
    if not pd.api.types.is_datetime64_any_dtype(df["ts"]):
        v = pd.to_numeric(df["ts"], errors="coerce")
        if v.dropna().max() < 10**11:  # секунды -> мс
            v = v * 1000
        df["ts"] = pd.to_datetime(v, unit="ms")
    return df

def update_symbol(symbol):
    path = os.path.join(OUT, f"oi_{symbol}.parquet")
    new = to_datetime(fetch_oi(symbol))
    if new.empty:
        print(f"{symbol} OI: API вернул пусто")
        return
    if os.path.exists(path):
        old = pd.read_parquet(path)
        old = to_datetime(old)
        merged = (pd.concat([old[["ts", "openInterest"]], new])
                  .drop_duplicates(subset=["ts"], keep="last")
                  .sort_values("ts"))
    else:
        merged = new
    merged.to_parquet(path, index=False)
    print(f"{symbol} OI: +{len(new)} строк (всего {len(merged)}) -> {path} (last: {merged['ts'].iloc[-1]})")

for sym in SYMBOLS:
    try:
        update_symbol(sym)
    except Exception as e:
        print(f"{sym} OI: ОШИБКА {type(e).__name__}: {e}")
