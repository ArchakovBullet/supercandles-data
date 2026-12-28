#!/usr/bin/env python3
"""
bybit_walkforward.py — walk-forward парного трейдинга Bybit (H1) с режим-фильтром.
Read-only по данным. Пишет CSV в logs/.
Схема: train 2000ч -> test 720ч, шаг 720ч. Beta — OLS на train (log-цены).
Режим-фильтр: ADF p<0.1 на последних 720ч train — иначе фолд пропускается.
z-score: rolling window=60. entry_z сетка, exit_z=0.5, time-stop 120ч (5 дней).
Funding: обе ноги (long платит при положительной ставке, short получает).
Fee: 0.13% на круг (taker 0.055%*2 + slip 0.01%*2).
"""
import os, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
from datetime import datetime
warnings.filterwarnings("ignore")

ROOT = "/root/finlab"
OUT_DIR = os.path.join(ROOT, "logs")
PAIRS = [("ETHUSDT", "SOLUSDT"), ("BTCUSDT", "ETHUSDT"), ("BTCUSDT", "SOLUSDT")]
WINDOW = 60
ENTRY_Z_GRID = [1.8, 2.2, 2.5, 3.0]
EXIT_Z = 0.5
TIME_STOP_BARS = 120
FEE = 0.0013
TRAIN_BARS = 2000
TEST_BARS = 720
ADF_WIN = 720
ADF_P_MAX = 0.1

def load_h1(ticker):
    p = os.path.join(ROOT, "data", "bybit", f"{ticker}_H1.parquet")
    if not os.path.exists(p): return None
    df = pd.read_parquet(p)[["begin","close"]].copy()
    df["begin"] = pd.to_datetime(df["begin"], errors="coerce")
    return df.dropna().sort_values("begin").reset_index(drop=True)

def load_funding(symbol):
    p = os.path.join(ROOT, "data", "bybit", f"funding_{symbol}.parquet")
    if not os.path.exists(p): return None
    df = pd.read_parquet(p)[["ts","fundingRate"]].copy()
    df["ts"] = pd.to_datetime(df["ts"], errors="coerce")
    return df.dropna().sort_values("ts").reset_index(drop=True)

def merge_pair(a, b):
    da, db = load_h1(a), load_h1(b)
    if da is None or db is None: return None
    m = pd.merge(da, db, on="begin", suffixes=("_a","_b")).sort_values("begin").reset_index(drop=True)
    m["la"] = np.log(m["close_a"].replace(0, np.nan))
    m["lb"] = np.log(m["close_b"].replace(0, np.nan))
    return m.dropna(subset=["la","lb"]).reset_index(drop=True)

def ols_beta(train):
    x = sm.add_constant(train["lb"].values)
    return float(sm.OLS(train["la"].values, x).fit().params[1])

def funding_pnl(entry_t, exit_t, pos, beta, f_a, f_b):
    tot = 0.0
    if f_a is not None:
        m = f_a[(f_a["ts"] > entry_t) & (f_a["ts"] <= exit_t)]
        tot -= pos * float(m["fundingRate"].sum())
    if f_b is not None:
        m = f_b[(f_b["ts"] > entry_t) & (f_b["ts"] <= exit_t)]
        tot += pos * beta * float(m["fundingRate"].sum())
    return tot

def simulate(test, beta, entry_z, exit_z, f_a, f_b, window=WINDOW):
    if len(test) < window + 2: return []
    spread = test["la"] - beta * test["lb"]
    mu = spread.rolling(window).mean()
    sd = spread.rolling(window).std()
    z = (spread - mu) / sd
    trades = []
    pos, entry_i = 0, 0
    for i in range(window, len(test)):
        if pd.isna(z.iloc[i]): continue
        if pos == 0:
            if z.iloc[i] >= entry_z:
                pos = -1; entry_i = i
            elif z.iloc[i] <= -entry_z:
                pos = 1; entry_i = i
        else:
            held = i - entry_i
            if held >= TIME_STOP_BARS or abs(z.iloc[i]) <= exit_z:
                fp = funding_pnl(test.iloc[entry_i]["begin"], test.iloc[i]["begin"], pos, beta, f_a, f_b)
                pnl = (spread.iloc[i] - spread.iloc[entry_i]) * pos - FEE + fp
                trades.append({"pnl": pnl, "held": held,
                               "fund": fp, "entry_z": float(z.iloc[entry_i])})
                pos = 0
    return trades

def stats(trades):
    if not trades:
        return {"n": 0, "pnl": 0.0, "wr": 0.0, "sharpe": 0.0, "avg": 0.0, "avg_hold": 0.0, "maxdd": 0.0, "fund": 0.0}
    t = np.array([tr["pnl"] for tr in trades])
    cum = np.cumsum(t)
    dd = cum - np.maximum.accumulate(cum)
    return {"n": len(t), "pnl": float(t.sum()), "wr": float((t > 0).mean()),
            "sharpe": float(t.mean() / t.std() * np.sqrt(365 * 24)) if t.std() > 0 else 0.0,
            "avg": float(t.mean()), "avg_hold": float(np.mean([tr["held"] for tr in trades])),
            "maxdd": float(dd.min()), "fund": float(np.mean([tr["fund"] for tr in trades]))}

def walk_forward(a, b, f_a, f_b):
    m = merge_pair(a, b)
    if m is None or len(m) < TRAIN_BARS + TEST_BARS: return []
    rows, fold = [], 0
    for i0 in range(0, len(m) - TRAIN_BARS - TEST_BARS + 1, TEST_BARS):
        train = m.iloc[i0:i0+TRAIN_BARS]
        test = m.iloc[i0+TRAIN_BARS:i0+TRAIN_BARS+TEST_BARS]
        fold += 1
        beta = ols_beta(train)
        spread_tr = train["la"] - beta * train["lb"]
        p = adfuller(spread_tr.values, maxlag=1)[1]
        if p >= ADF_P_MAX:
            continue  # режим-фильтр: фолд пропущен
        for ez in ENTRY_Z_GRID:
            s = stats(simulate(test, beta, ez, EXIT_Z, f_a, f_b))
            rows.append({"pair": f"{a}/{b}", "fold": fold, "fold_end": test["begin"].iloc[-1],
                         "adf_p": round(p, 3), "entry_z": ez, **s})
    return rows

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_rows = []
    for a, b in PAIRS:
        print(f"=== {a}/{b} ===")
        rows = walk_forward(a, b, load_funding(a), load_funding(b))
        print(f"  фолдов пройдено фильтром: {len(set(r['fold'] for r in rows)) if rows else 0}")
        all_rows.extend(rows)
    if not all_rows:
        print("Ни один фолд не прошёл режим-фильтр."); return
    out = pd.DataFrame(all_rows)
    ts = datetime.now().strftime("%Y-%m-%d_%H%M")
    path = os.path.join(OUT_DIR, f"bybit_walkforward_{ts}.csv")
    out.to_csv(path, index=False)
    print("Сохранено:", path, f"(rows={len(out)})")
    agg = out.groupby(["pair","entry_z"]).agg(
        n=("n","sum"), pnl=("pnl","mean"), wr=("wr","mean"), sharpe=("sharpe","mean"),
        fund=("fund","mean"), maxdd=("maxdd","mean"), folds=("fold","nunique")).reset_index()
    for p in agg["pair"].unique():
        print("---", p, "---")
        for _, r in agg[agg.pair == p].iterrows():
            print(f"  entry_z={r['entry_z']}: n={int(r['n'])} pnl/fold={r['pnl']:+.4f} wr={r['wr']:.3f} "
                  f"sharpe={r['sharpe']:+.2f} fund/fold={r['fund']:+.5f} maxdd={r['maxdd']:+.4f} folds={int(r['folds'])}")

if __name__ == "__main__":
    main()
