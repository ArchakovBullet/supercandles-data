#!/usr/bin/env python3
"""crypto_paper_signals.py — бумажные сигналы ETH/SOL (H1). Без API-ключей и денег.
Логика = walkforward v1: OLS-beta train 2000ч, ADF p<0.1, z-окно 60, entry |z|>=1.8,
exit |z|<0.5, time-stop 120ч.
Управление (как у парных роботов): data/crypto_signals/control_ETHSOL.json
  enabled=false + command=STOP  -> закрыть позицию (reason=stop), cron-прогоны SKIPPED
  paused=true  + command=PAUSE  -> позиция ведётся, новых входов нет
  command=START                 -> возобновление
Команду пишет дашборд, скрипт применяет её и стирает из файла."""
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
CTL_JSON = OUT / 'control_ETHSOL.json'
COLS = 'side,open_time,close_time,entry_z,exit_z,bars,reason,pnl_z'

def _env_key(key):
    import os as _os
    v = _os.environ.get(key, '')
    if v:
        return v
    env_f = Path('/root/finlab/.env')
    if env_f.exists():
        try:
            for _line in env_f.read_text().splitlines():
                _line = _line.strip()
                if _line.startswith(key + '='):
                    return _line.split('=', 1)[1].strip()
        except Exception:
            pass
    return ''

def send_vk(msg):
    """VK-уведомление в группу; ошибка/отсутствие настроек никогда не роняет робота."""
    try:
        token = _env_key('VK_TOKEN')
        peer = _env_key('VK_GROUP_ID')
        if not token or not peer:
            print('VK skip: нет VK_TOKEN/VK_GROUP_ID', flush=True)
            return
        import time as _time
        import vk_api
        vk = vk_api.VkApi(token=token).get_api()
        vk.messages.send(peer_id=int(peer), message=msg, random_id=int(_time.time() * 1000))
        print('VK sent', flush=True)
    except Exception as e:
        print(f'VK error: {e}', flush=True)

def load(sym):
    df = pd.read_parquet(ROOT / 'data' / 'bybit' / f'{sym}_H1.parquet')
    return df.drop_duplicates('begin').sort_values('begin').reset_index(drop=True)

def load_ctl():
    if CTL_JSON.exists():
        try:
            d = json.loads(CTL_JSON.read_text())
            return {'enabled': bool(d.get('enabled', True)),
                    'paused': bool(d.get('paused', False)),
                    'command': str(d.get('command', '')).upper()}
        except Exception:
            pass
    return {'enabled': True, 'paused': False, 'command': ''}

def save_ctl(c):
    CTL_JSON.write_text(json.dumps(c))

def close_trade(pos, z, now, reason):
    pnl = (pos['entry_z'] - z) * (1 if pos['side'] == 'short_spread' else -1)
    header = not SIG_CSV.exists()
    with open(SIG_CSV, 'a') as f:
        if header:
            f.write(COLS + '\n')
        f.write(f"{pos['side']},{pos['open_time']},{now},{pos['entry_z']},{z:.3f},{pos['bars']},{reason},{pnl:+.4f}\n")
    print(f'CLOSE {pos["side"]} z={z:+.2f} reason={reason} pnl_z={pnl:+.4f}', flush=True)
    _vk_mark = '⚠️ ' if reason == 'stop' else ''
    send_vk(f'🪙 ETH/SOL paper: {_vk_mark}CLOSE ({reason}) | PnL={pnl:+.2f}z | exit z={z:+.2f} | {pos["bars"]}ч в позиции')

def main():
    a, b = load(PAIR[0]), load(PAIR[1])
    df = pd.merge(a[['begin', 'close']], b[['begin', 'close']], on='begin', suffixes=('_a', '_b')).dropna().reset_index(drop=True)
    need = TRAIN + Z_WIN + 1
    if len(df) < need:
        print(f'мало данных: {len(df)} < {need}', flush=True); return
    la, lb = np.log(df['close_a'].iloc[-need:]), np.log(df['close_b'].iloc[-need:])
    sla, slb = la.iloc[:-Z_WIN-1], lb.iloc[:-Z_WIN-1]
    beta = np.polyfit(sla, slb, 1)[0]
    p = adfuller((slb - beta * sla).values, result_object=False)[1]
    spread = lb - beta * la
    mu, sd = spread.iloc[-Z_WIN-1:-1].mean(), spread.iloc[-Z_WIN-1:-1].std(ddof=1)
    z = float((spread.iloc[-1] - mu) / sd) if sd > 0 else 0.0
    now = str(df['begin'].iloc[-1])

    pos = json.loads(POS_JSON.read_text()) if POS_JSON.exists() else None
    ctl = load_ctl()
    cmd = ctl['command']

    if cmd == 'STOP':
        if pos:
            close_trade(pos, z, now, 'stop')
            pos = None
        ctl = {'enabled': False, 'paused': False, 'command': ''}
    elif cmd == 'PAUSE':
        ctl = {'enabled': True, 'paused': True, 'command': ''}
    elif cmd == 'START':
        ctl = {'enabled': True, 'paused': False, 'command': ''}
    save_ctl(ctl)

    if not ctl['enabled']:
        print(f'SKIPPED {now}: робот остановлен (Старт в дашборде для возобновления)', flush=True)
        return

    if pos:
        pos['bars'] += 1
        reason = 'z_exit' if abs(z) < EXIT else ('time_stop' if pos['bars'] >= TSTOP else None)
        if reason:
            close_trade(pos, z, now, reason)
            pos = None
    if pos is None and not ctl['paused'] and p < ADF_P and abs(z) >= ENTRY:
        side = 'short_spread' if z >= ENTRY else 'long_spread'
        pos = dict(side=side, open_time=now, entry_z=round(z, 3), bars=0, adf_p=round(p, 4))
        print(f'OPEN {side} z={z:+.2f} adf_p={p:.3f}', flush=True)
        send_vk(f'🪙 ETH/SOL paper: OPEN {side} | z={z:+.2f} | beta={beta:.3f} | adf_p={p:.3f}')
    if pos:
        POS_JSON.write_text(json.dumps(pos))
    elif POS_JSON.exists():
        POS_JSON.unlink()
    tag = ' PAUSED' if ctl['paused'] else ''
    st_ = f'{pos["side"]}(bars={pos["bars"]})' if pos else '-'
    from datetime import timezone, timedelta
    from datetime import timezone, timedelta
    from datetime import datetime as _dt
    _msk = _dt.now(timezone(timedelta(hours=3)))
    print(f'STATUS {now} MSK={_msk:%d.%m %H:%M} beta={beta:.4f} z={z:+.2f} adf_p={p:.3f} regime={"ON" if p < ADF_P else "OFF"} pos={st_}{tag}', flush=True)
    try:
        import sqlite3 as _sq
        with _sq.connect('/root/finlab/data/algopack.db') as _con:
            _con.execute('INSERT INTO signals(ts,beta,z,adf_p,regime,pos,tag) VALUES (?,?,?,?,?,?,?)',
                         (str(now), float(beta), float(z), float(p), 'ON' if p < ADF_P else 'OFF', str(st_), str(tag)))
    except Exception as _e:
        print(f'DB write error: {_e}', flush=True)

if __name__ == '__main__':
    main()
