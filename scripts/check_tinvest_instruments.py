#!/usr/bin/env python3
"""Сравнить инструменты T-Invest с нашими 'старыми' D1-тикерами."""
import os, sys, json, requests, glob, time

# Загрузка токена из .env
with open('/root/finlab/.env') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            os.environ[k.strip()] = v.strip()

TOKEN = os.getenv('TINVEST_TOKEN')
if not TOKEN:
    print('❌ TINVEST_TOKEN не найден в .env')
    sys.exit(1)

HEADERS = {'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json'}
API_URL = 'https://invest-public-api.tinkoff.ru/rest/tinkoff.public.invest.api.contract.v1.InstrumentsService'

def get_instruments(method):
    """Получить список инструментов через REST API."""
    resp = requests.post(f'{API_URL}/{method}', headers=HEADERS, 
                         json={'instrument_status': 1}, timeout=30)
    if resp.status_code != 200:
        print(f'❌ {method}: {resp.status_code} {resp.text[:200]}')
        return []
    return resp.json().get('instruments', [])

print('🔄 Загружаем инструменты из T-Invest...')

# Получаем акции и фьючерсы
shares = get_instruments('Shares')
futures = get_instruments('Futures')
etfs = get_instruments('Etfs')
currencies = get_instruments('Currencies')

print(f'✅ Акции: {len(shares)}')
print(f'✅ Фьючерсы: {len(futures)}')
print(f'✅ ETF: {len(etfs)}')
print(f'✅ Валюты: {len(currencies)}')

# Фильтруем только MOEX
shares_moex = [s for s in shares if s.get('exchange', '') == 'MOEX' or s.get('real_exchange', '') == 'MOEX']
futures_moex = [f for f in futures if f.get('exchange', '') in ('MOEX', 'FORTS')]

print(f'\n📊 MOEX акций: {len(shares_moex)}')
print(f'📊 MOEX фьючерсов: {len(futures_moex)}')

# Собираем все тикеры MOEX
tinvest_tickers = set()
for s in shares_moex:
    tinvest_tickers.add(s['ticker'])
for s in shares:
    if s.get('exchange') in ('MOEX', 'FORTS', 'SPB_MOEX'):
        tinvest_tickers.add(s['ticker'])
for f in futures_moex:
    tinvest_tickers.add(f['ticker'])
for f in futures:
    if f.get('exchange') in ('MOEX', 'FORTS'):
        tinvest_tickers.add(f['ticker'])

# Наши старые D1-тикеры (>25ч)
now = time.time()
our_old = []
for f in glob.glob('/root/finlab/data/candles/*_D1.parquet'):
    age_h = (now - os.path.getmtime(f)) / 3600
    if age_h > 25:
        name = os.path.basename(f).replace('_D1.parquet','')
        our_old.append((age_h, name))

print(f'\n📊 Наших старых D1-тикеров (>25ч): {len(our_old)}')

# Сравнение
found_in_tinvest = []
not_found = []
for age_h, name in sorted(our_old, reverse=True):
    if name.upper() in tinvest_tickers or name in tinvest_tickers:
        found_in_tinvest.append((age_h, name))
    else:
        not_found.append((age_h, name))

print(f'\n🔍 Из них есть в T-Invest (живые): {len(found_in_tinvest)}')
print(f'🔍 Нет в T-Invest (мёртвые): {len(not_found)}')

print(f'\n=== ЕСТЬ В T-INVEST (можно попробовать починить сборщик) ===')
for age_h, name in sorted(found_in_tinvest):
    print(f'  {name}: {age_h:.1f}ч ({age_h/24:.1f}дн)')

print(f'\n=== НЕТ В T-INVEST (реально мёртвые — можно исключить) ===')
for age_h, name in sorted(not_found, reverse=True):
    print(f'  {name}: {age_h:.1f}ч ({age_h/24:.1f}дн)')
