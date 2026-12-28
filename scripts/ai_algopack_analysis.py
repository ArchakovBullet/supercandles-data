#!/usr/bin/env python3
"""ai_algopack_analysis.py — свободный AI-анализ Algopack по IMOEXF и CNYRUBF."""
import os, sys, json, logging
from datetime import datetime
from pathlib import Path
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.header import Header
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
    return df.tail(6).to_dict('records') if len(df) else None

def read_price_series(ticker):
    p = ROOT / 'data' / 'tradestats' / f'{ticker}_tradestats.parquet'
    if not p.exists(): return None
    df = pd.read_parquet(p)
    cols = {c.lower(): c for c in df.columns}
    close_col = next((cols[k] for k in cols if 'close' in k or k in ('prclose', 'price', 'pr_vwap')), None)
    if close_col is None: return None
    tcol = next((cols[k] for k in cols if 'date' in k or k in ('ts', 'begin', 'time')), None)
    sub = df.tail(6).copy()
    if tcol:
        sub['dt'] = pd.to_datetime(sub[tcol], errors='coerce')
        items = [f"{r['dt']:%H:%M} {close_col}={r[close_col]}" for _, r in sub.iterrows()]
    else:
        items = [f"{close_col}={v}" for v in sub[close_col]]
    return '; '.join(items)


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
    for t in TICKERS:
        try:
            lv = read_price_series(t)
            parts.append(f"\nЦЕНЫ {t} (последние 6 бар): {lv if lv else 'нет данных'}")
        except Exception as e:
            parts.append(f"\nЦЕНЫ {t}: ошибка {e}")
    context = '\n'.join(parts)

    prompt = f"""Ты — аналитик FinLab. Проанализируй Algopack-данные по IMOEXF и CNYRUBF (FutOI, HI2, MegaAlerts, TradeStats, RVI).

{context}

Проанализируй по методологии Order Flow: классификация цена+OI (новые деньги / short covering / long liquidation), CVD (disb, vol_b/vol_s: buy absorption / sell absorption), подтверждение OI + CVD + цена.

ЖЁСТКИЕ ПРАВИЛА:
- Уровни цены и время — ТОЛЬКО из блока «ЦЕНЫ ...» и переданных данных. Не выдумывай уровни и время.
- Пунктов анализа 1–3 и расчётных таблиц НЕ пишу — только финальный формат ниже.
- «Проверить на WF» не пиши.

ФОРМАТ ОТВЕТА (строго):
Если есть сильный сигнал — сначала карточка топ-сигнала:

════════════════════════════════════
 ★ {{ТИКЕР}} — ТОП-СИГНАЛ ДНЯ
 Сигнал: LONG|SHORT (сильный) · Уверенность: высокая|низкая
════════════════════════════════════

 ТФ 10м — {{суть}} ({{время событий МСК}})
   {{цена -> цена}} · {{ключевые метрики}}
   ▲ {{уровень подтверждения}}
   ▼ {{уровень ослабления/усиления}}

 ТФ 4ч — {{суть}}
   {{метрики, фон, риски}}

Прочие тикеры — по одной строке:
{{ТИКЕР}}   {{СИГНАЛ}}·{{сила}}   10м: {{суть с уровнями и временем}}   4ч: {{суть}}

Если сильных сигналов нет — все тикеры строками, карточку не рисуй.
ВАЖНО: SuperCandles собираются ТОЛЬКО по акциям — для IMOEXF/CNYRUBF их нет (норма).
TradeStats подаётся tail(6) (последний час 10м-баров) — учитывай только эти строки, «обрезаны» не пиши."""

    api_key = os.getenv('VSEGPT_API_KEY', '')
    url = 'https://api.vsegpt.ru/v1/chat/completions'
    try:
        import requests
        r = requests.post(url, headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
                          json={'model': 'deepseek/deepseek-chat', 'messages': [{'role': 'user', 'content': prompt}],
                                'max_tokens': 3000, 'temperature': 0.3}, timeout=120)
        r.raise_for_status()
        answer = r.json()['choices'][0]['message']['content']
        fname = LOGS / f'{now:%Y%m%d_%H%M}.md'
        fname.write_text(f'# AI Algopack Analysis {now:%Y-%m-%d %H:%M}\n\n{answer}\n')
        email_from = os.getenv('YANDEX_EMAIL', '')
        email_pass = os.getenv('YANDEX_APP_PASSWORD', '')
        email_to = os.getenv('REPORT_EMAIL_TO', email_from)
        if email_from and email_pass:
            send_email(f'AI Algopack Analysis {now:%Y-%m-%d %H:%M}', answer, email_from, email_pass, email_to)
            log.info(f'email sent to {email_to}')
        log.info(f'saved: {fname}')
        print(answer)
    except Exception as e:
        log.error(f'VseGPT error: {e}')


def send_email(subject, body, email_from, email_pass, email_to):
    try:
        msg = MIMEText(body, 'plain', 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        msg['From'] = email_from
        msg['To'] = email_to
        with smtplib.SMTP('smtp.yandex.ru', 587, timeout=30) as s:
            s.starttls()
            s.login(email_from, email_pass)
            s.sendmail(email_from, [email_to], msg.as_string())
        return True
    except Exception as e:
        log.error(f'email error: {e}')
        return False


if __name__ == '__main__':
    main()
