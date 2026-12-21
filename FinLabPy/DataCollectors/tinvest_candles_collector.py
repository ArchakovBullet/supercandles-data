#!/usr/bin/env python3
"""T-Invest candles collector: T-Invest API → data/candles/{ticker}_{tf}.parquet."""
import os, sys, json, logging, time, argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from t_tech.invest import Client, CandleInterval

load_dotenv('/root/finlab/.env')

ROOT = Path('/root/finlab')
CANDLES_DIR = ROOT / 'data' / 'candles'
CANDLES_DIR.mkdir(parents=True, exist_ok=True)
CONTRACT_CACHE = ROOT / 'FinLabPy' / 'DataCollectors' / 'contract_cache.json'
TICKERS_CONFIG = ROOT / 'FinLabPy' / 'DataCollectors' / 'tickers_config.json'
ERROR_STATE = ROOT / 'logs' / 'tinvest_errors_state.json'
LOG_FILE = ROOT / 'logs' / 'tinvest_candles_collector.log'

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s',
                    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()])
log = logging.getLogger(__name__)
logging.getLogger('t_tech').setLevel(logging.WARNING)
logging.getLogger('grpc').setLevel(logging.WARNING)

TF_MAP = {
    'M10': CandleInterval.CANDLE_INTERVAL_10_MIN,
    'H1': CandleInterval.CANDLE_INTERVAL_HOUR,
    'H4': CandleInterval.CANDLE_INTERVAL_4_HOUR,
    'D1': CandleInterval.CANDLE_INTERVAL_DAY,
}
TF_DELTA = {'M10': timedelta(minutes=10), 'H1': timedelta(hours=1),
            'H4': timedelta(hours=4), 'D1': timedelta(days=1)}
MSK = timezone(timedelta(hours=3))


def load_tickers():
    cfg = json.load(open(TICKERS_CONFIG))
    stocks = cfg.get('stocks', [])
    futures = cfg.get('futures', [])
    cc = json.load(open(CONTRACT_CACHE)) if CONTRACT_CACHE.exists() else {}
    return stocks, futures, cc


def build_mapping(client, stocks, futures, cc):
    """ticker → instrument_id (FIGI для акций, {code}_SPBFUT для фьючерсов)."""
    shares = {s.ticker: s.figi for s in client.instruments.shares().instruments}
    mapping = {}
    for t in stocks:
        if t in shares:
            mapping[t] = shares[t]
    for t in futures:
        if t in ('TR', 'AS'):
            continue  # TR, AS нет в T-Invest
        code = cc.get(t, {}).get('code')
        if code:
            mapping[t] = f'{code}_SPBFUT'
    mapping.setdefault('IMOEXF', 'IMOEXF_SPBFUT')
    return mapping


def q2f(q):
    return float(q.units) + float(q.nano) / 1e9


def last_end(path):
    if not path.exists():
        return None
    try:
        df = pd.read_parquet(path)
        if 'end' in df.columns and len(df):
            return pd.to_datetime(df['end']).max().to_pydatetime()
    except Exception:
        pass
    return None


def send_vk(msg):
    try:
        import vk_api
        vk = vk_api.VkApi(token=os.getenv('VK_TOKEN'))
        vk.method('messages.send', {
            'peer_id': int(os.getenv('VK_GROUP_ID', '0')),
            'message': msg, 'random_id': 0,
        })
    except Exception as e:
        log.error(f'VK send error: {e}')


def load_error_state():
    if ERROR_STATE.exists():
        try:
            return json.loads(ERROR_STATE.read_text())
        except Exception:
            pass
    return {}


def save_error_state(state):
    ERROR_STATE.parent.mkdir(parents=True, exist_ok=True)
    ERROR_STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def main(tf_filter=None):
    token = os.getenv('TINVEST_TOKEN') or os.getenv('TINKOFF_TOKEN')
    if not token:
        log.error('TINVEST_TOKEN missing')
        return
    stocks, futures, cc = load_tickers()
    now_msk = datetime.now(MSK)
    err_state = load_error_state()
    new_errors = []

    with Client(token) as client:
        mapping = build_mapping(client, stocks, futures, cc)
        log.info(f'tickers: {len(mapping)} (stocks={len(stocks)}, futures={len(futures)})')

        for ticker, iid in mapping.items():
            for tf, interval in TF_MAP.items():
                if tf_filter and tf != tf_filter:
                    continue
                path = CANDLES_DIR / f'{ticker}_{tf}.parquet'
                last = last_end(path)
                from_dt = (last - timedelta(hours=1)) if last else (datetime.now(timezone.utc) - timedelta(days=7))
                if from_dt.tzinfo is None:
                    from_dt = from_dt.replace(tzinfo=timezone.utc)
                to_dt = datetime.now(timezone.utc)
                try:
                    candles = list(client.get_all_candles(
                        instrument_id=iid, from_=from_dt, to=to_dt, interval=interval))
                    if not candles:
                        continue
                    rows = []
                    for c in candles:
                        begin = c.time.astimezone(MSK).replace(tzinfo=None)
                        end = (c.time + TF_DELTA[tf]).astimezone(MSK).replace(tzinfo=None)
                        close = q2f(c.close)
                        vol = int(c.volume)
                        rows.append({
                            'open': q2f(c.open), 'close': close, 'high': q2f(c.high),
                            'low': q2f(c.low), 'value': close * vol, 'volume': vol,
                            'begin': begin, 'end': end,
                        })
                    new_df = pd.DataFrame(rows)
                    if path.exists():
                        old = pd.read_parquet(path)
                        if 'begin' not in old.columns or 'end' not in old.columns:
                            log.warning(f'{ticker} {tf}: старый parquet без begin/end — перезаписываем')
                            df = new_df
                        else:
                            old['begin'] = pd.to_datetime(old['begin'], errors='coerce')
                            old['end'] = pd.to_datetime(old['end'], errors='coerce')
                            df = pd.concat([old, new_df]).drop_duplicates(subset=['begin']).sort_values('begin')
                    else:
                        df = new_df
                    df['begin'] = pd.to_datetime(df['begin'], errors='coerce')
                    df['end'] = pd.to_datetime(df['end'], errors='coerce')
                    df.to_parquet(path, index=False)
                    log.info(f'{ticker} {tf}: +{len(new_df)} (total {len(df)})')
                    time.sleep(0.5)
                    err_state.pop(f'{ticker}_{tf}', None)
                except Exception as e:
                    key = f'{ticker}_{tf}'
                    err_str = str(e)
                    if 'NOT_FOUND' in err_str:
                        log.warning(f'{ticker} {tf}: NOT_FOUND (контракт истёк/сменён) — skip')
                        continue
                    if 'RESOURCE_EXHAUSTED' in err_str:
                        log.warning(f'{ticker} {tf}: RESOURCE_EXHAUSTED (лимит 600/мин) — skip')
                        time.sleep(1)
                        continue
                    if key not in err_state:
                        msg = (f'⚠️ T-Invest ошибка | {now_msk:%d.%m %H:%M} | '
                               f'{ticker} | {tf} | {err_str[:120]}')
                        log.error(msg)
                        new_errors.append(msg)
                        err_state[key] = now_msk.strftime('%Y-%m-%d %H:%M:%S')

    if new_errors:
        send_vk('\n'.join(new_errors[:10]))
    save_error_state(err_state)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tf', default=None)
    args = parser.parse_args()
    main(tf_filter=args.tf)
    main(tf_filter=args.tf)
