#!/usr/bin/env python3
"""ai_algopack_analysis.py — свободный AI-анализ Algopack по IMOEXF и CNYRUBF."""
import os, sys, json, logging
from datetime import datetime
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv

load_dotenv('/root/finlab/.env')
ROOT = Path('/root/finlab')
LOGS = ROOT / 'logs' / 'ai_algopack'
LOGS.mkdir(parents=True, exist_ok=True)
LOG_FILE = ROOT / 'logs' / 'ai_algopack_cron.log'
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s',
                    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()])
log = logging.getLogger(__name__)

TICKERS = ['IMOEXF', 'CNYRUBF']


def read_futoi(ticker):
    p = ROOT / 'data' / 'futoi_1h' / 'futoi_1h.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    d = df[df['ticker'] == ticker].tail(3)
    return d.to_dict('records') if len(d) else None


def read_hi2(ticker):
    p = ROOT / 'data' / 'hi2' / f'{ticker}_hi2.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    return df.tail(3).to_dict('records') if len(df) else None


def read_mega(ticker):
    p = ROOT / 'data' / 'mega_alerts' / f'{ticker}_alerts.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    return df.tail(5).to_dict('records') if len(df) else None


def read_tradestats(ticker):
    p = ROOT / 'data' / 'tradestats' / f'{ticker}_tradestats.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    return df.tail(3).to_dict('records') if len(df) else None


def read_rvi():
    p = ROOT / 'data' / 'sector_indices' / 'RVI_D1.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    return df.tail(1).to_dict('records') if len(df) else None


def read_supercandles(ticker):
    p = ROOT / 'data' / 'supercandles' / f'{ticker}_supercandles.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    return df.tail(3).to_dict('records') if len(df) else None


def main():
    now = datetime.now()
    parts = []
    for t in TICKERS:
        parts.append(f"\n=== {t} ===")
        for name, fn in [('FutOI', read_futoi), ('HI2', read_hi2), ('MegaAlerts', read_mega),
                         ('TradeStats', read_tradestats), ('SuperCandles', read_supercandles)]:
            try:
                d = fn(t)
                parts.append(f"\n{name}: {json.dumps(d, default=str)[:1500] if d else 'нет данных'}")
            except Exception as e:
                parts.append(f"\n{name}: ошибка {e}")
    parts.append(f"\nRVI: {json.dumps(read_rvi(), default=str)[:500]}")
    context = '\n'.join(parts)

    prompt = f"""Ты — аналитик FinLab. Проанализируй Algopack-данные по IMOEXF и CNYRUBF (FutOI, HI2, MegaAlerts, TradeStats, SuperCandles, RVI).

{context}

Вопрос: есть ли сигнал разворота/продолжения тренда на 10м (краткосрочно) и 4ч (среднесрочно)?
Дай ОДИН конкретный вывод по каждому тикеру:
- сигнал: LONG / SHORT / нет
- сила: слабый / средний / сильный
- уверенность: низкая / средняя / высокая
- одна главная гипотеза (1-2 строки)
Если данных мало — скажи «нет данных для вывода». Не предлагай «проверить на WF» — это не вывод.
ВАЖНО: SuperCandles собираются ТОЛЬКО по акциям (не по фьючерсам) — для IMOEXF/CNYRUBF SuperCandles нет (это норма, не аномалия).
TradeStats по IMOEXF/CNYRUBF есть, но в промпт передаётся tail(3) — 3 последние строки (не вся история). Это ограничение скрипта, не баг данных. Не пиши «обрезаны» — просто учитывай, что видишь 3 строки."""

    api_key = os.getenv('VSEGPT_API_KEY', '')
    url = 'https://api.vsegpt.ru/v1/chat/completions'
    try:
        import requests
        r = requests.post(url, headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
                          json={'model': 'deepseek/deepseek-chat', 'messages': [{'role': 'user', 'content': prompt}],
                                'max_tokens': 1500, 'temperature': 0.3}, timeout=120)
        r.raise_for_status()
        answer = r.json()['choices'][0]['message']['content']
        fname = LOGS / f'{now:%Y%m%d_%H%M}.md'
        fname.write_text(f"# AI Algopack Analysis {now:%Y-%m-%d %H:%M}\n\n{answer}\n")
        log.info(f'saved: {fname}')
        print(answer)
    except Exception as e:
        log.error(f'VseGPT error: {e}')


if __name__ == '__main__':
    main()
