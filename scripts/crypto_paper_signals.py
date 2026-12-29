#!/usr/bin/env python3
"""crypto_paper_signals.py — бумажные сигналы ETH/SOL (H1). Без API-ключей и денег.
Логика = walkforward v1: OLS-beta на train 2000ч, ADF-фильтр (p<0.1 на train),
z-score окно 60, entry |z|>=1.8, exit |z|<0.5, time-stop 120ч.
Артефакты: data/crypto_signals/{trades_ETHSOL.csv, position_ETHSOL.json}
Статус для дашборда — строка STATUS в stdout (лог: logs/crypto_signals.log)."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

ROOT = Path('/root/finlab')
OUT = ROOT / 'data' / 'crypto_signals'
OUT.mkdir(parents=True, exist_ok=True)
PAIR = ('ETHUSDT', 'SOLUSDT')
TRAIN, Z_WIN = 2000, 60
ENTRY, EXIT, TSTOP, ADF_P = 1.8, 0.5, 120, 0.1
SIG_CSV = OUT / 'trades_ETHSOL.csv'
POS_JSON = OUT / 'position_ETHSOL.json'
COLS = 'side,open_time,close_time,entry_z,exit_z,bars,reason,pnl_z'

def load(sym):
    df = pd.read_parquet(ROOT / 'data' / 'bybit' / f'{sym}_H1.parquet')
    return df.drop_duplicates('begin').sort_values('begin').reset_index(drop=True)

def main():
    a, b = load(PAIR[0]), load(PAIR[1])
    df = pd.merge(a[['begin', 'close']], b[['begin', 'close']], on='begin', suffixes=('_a', '_b')).dropna().reset_index(drop=True)
    need = TRAIN + Z_WIN + 1
    if len(df) < need:
        print(f'мало данных: {len(df)} < {need}', flush=True); return
    la, lb = np.log(df['close_a'].iloc[-need:]), np.log(df['close_b'].iloc[-need:])
    sla, slb = la.iloc[:-Z_WIN-1], lb.iloc[:-Z_WIN-1]           # train, без окна z
    beta = np.polyfit(sla, slb, 1)[0]
    p = adfuller((slb - beta * sla).values, result_object=False)[1]                  # стационарность train
    spread = lb - beta * la
    mu, sd = spread.iloc[-Z_WIN-1:-1].mean(), spread.iloc[-Z_WIN-1:-1].std(ddof=1)
    z = float((spread.iloc[-1] - mu) / sd) if sd > 0 else 0.0
    now = str(df['begin'].iloc[-1])

    pos = json.loads(POS_JSON.read_text()) if POS_JSON.exists() else None
    if pos:
        pos['bars'] += 1
        reason = 'z_exit' if abs(z) < EXIT else ('time_stop' if pos['bars'] >= TSTOP else None)
        if reason:
            pnl = (pos['entry_z'] - z) * (1 if pos['side'] == 'short_spread' else -1)
            row = ','.join(str(pos.get(k, '')) for k in
                           ['side', 'open_time', 'close_time', 'entry_z', 'exit_z', 'bars', 'reason', 'pnl_z'])
            header = not SIG_CSV.exists()
            with open(SIG_CSV, 'a') as f:
                if header: f.write(COLS + '\n')
                f.write(f"{pos['side']},{pos['open_time']},{now},{pos['entry_z']},{z:.3f},{pos['bars']},{reason},{pnl:+.4f}\n")
            print(f'CLOSE {pos["side"]} z={z:+.2f} reason={reason} pnl_z={pnl:+.4f}', flush=True)
            pos = None
    if pos is None and p < ADF_P and abs(z) >= ENTRY:
        side = 'short_spread' if z >= ENTRY else 'long_spread'
        pos = dict(side=side, open_time=now, entry_z=round(z, 3), bars=0, adf_p=round(p, 4))
        print(f'OPEN {side} z={z:+.2f} adf_p={p:.3f}', flush=True)
    if pos:
        POS_JSON.write_text(json.dumps(pos))
    elif POS_JSON.exists():
        POS_JSON.unlink()
    st = f'{pos["side"]}(bars={pos["bars"]})' if pos else '-'
    print(f'STATUS {now} beta={beta:.4f} z={z:+.2f} adf_p={p:.3f} regime={"ON" if p < ADF_P else "OFF"} pos={st}', flush=True)

if __name__ == '__main__':
    main()
