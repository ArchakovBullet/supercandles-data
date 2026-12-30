#!/usr/bin/env python3
"""
bybit_collector.py — сборщик свечей Bybit (read-only) в data/bybit/.
Символы: BTCUSDT, ETHUSDT, SOLUSDT. TF: H4, M10 (по умолчанию).
Формат: begin, open, high, low, close, volume (как MOEX).
"""
import os, time, requests
import pandas as pd
from datetime import datetime, timezone

BASE = 'https://api.bybit.com'
OUT = '/root/finlab/data/bybit'
SYMBOLS = ['BTCUSDT','ETHUSDT','SOLUSDT']
# M10 удалён: всегда пуст, удваивал нагрузку на лимит
TF_MAP = {'H4':'240'}
INTERVAL_MS = {iv: int(mins) * 60 * 1000 for iv, mins in TF_MAP.items()}

def fetch_kline(symbol, interval, start_ms=None, pages=2, limit=1000):
    # Инкремент: только бары с begin >= start_ms — 1-2 запроса вместо 10 страниц
    out = []
    for _ in range(pages):
        params = {'category':'linear','symbol':symbol,'interval':interval,'limit':limit}
        if start_ms:
            params['start'] = start_ms
        j = None
        for attempt, wait in enumerate([5, 15, 30], start=1):
            try:
                r = requests.get(f'{BASE}/v5/market/kline', params=params, timeout=20)
                r.raise_for_status()
                j = r.json()
                if j.get('retCode') != 0:
                    raise RuntimeError(j.get('retMsg'))
                break
            except Exception as e:
                if attempt == 3:
                    raise
                print(f"  retry {attempt}/3 через {wait}s: {e}", flush=True)
                time.sleep(wait)
        lst = j.get('result', {}).get('list', [])
        if not lst:
            break
        out.extend(lst)
        # list: [start, open, high, low, close, volume, turnover] — свежие сверху
        oldest = int(lst[-1][0])
        start_ms = oldest + INTERVAL_MS[interval]  # пагинация вперёд по start
        time.sleep(0.3)
    if not out:
        return pd.DataFrame()
    df = pd.DataFrame(out, columns=['start','open','high','low','close','volume','turnover'])
    for c in ['open','high','low','close','volume','turnover']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df['begin'] = pd.to_datetime(df['start'].astype('int64'), unit='ms', utc=True).dt.tz_convert(None)
    df = df.dropna(subset=['begin','close']).drop_duplicates(subset=['begin']).sort_values('begin').reset_index(drop=True)
    return df[['begin','open','high','low','close','volume']]

def main():
    os.makedirs(OUT, exist_ok=True)
    for sym in SYMBOLS:
        for tf, interval in TF_MAP.items():
            try:
                path = os.path.join(OUT, f"{sym}_{tf}.parquet")
                step_ms = INTERVAL_MS[interval]
                if os.path.exists(path):
                    df_old = pd.read_parquet(path)
                    start_ms = int(pd.Timestamp(df_old['begin'].max()).value // 1_000_000)
                else:
                    df_old = pd.DataFrame()
                    start_ms = None  # первый запуск: полная история
                df_new = fetch_kline(sym, interval, start_ms=start_ms, limit=1000)
                now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
                cutoff = now_utc - pd.Timedelta(minutes=step_ms // 60_000)
                df_new = df_new[df_new['begin'] <= cutoff]  # незакрытый бар не пишем
                if df_old.empty and df_new.empty:
                    print(f"{sym} {tf}: пусто"); continue
                df = pd.concat([df_old, df_new]).drop_duplicates(subset=['begin'], keep='last').sort_values('begin').reset_index(drop=True)
                df.to_parquet(path, index=False)
                print(f"{sym} {tf}: +{len(df_new)} строк (всего {len(df)}) -> {path} (last: {df['begin'].iloc[-1]})", flush=True)
            except Exception as e:
                print(f"{sym} {tf}: ERROR {e}", flush=True)

if __name__ == '__main__':
    main()
