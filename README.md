# FinLabPy — Паспорт для AI-ассистента

**Актуально на:** 24.12.2026
**Commit:** актуальный хэш — `git log -1` в ветке master
**Сервер:** `91.132.188.99` (FirstVDS), `/root/finlab`
**Python:** `/root/finlab/venv/bin/python`
**Статус:** Штатная работа. Cron восстановлен 23.12 (снапшот kb/crontab.txt + автоснапшот ежечасно). OWUI отключён 23.12.

---

## ВАЖНО: Как читать контекст

**Этот README — стабильный «паспорт» проекта.** Меняется редко.

**Живая история — в WORK_LOG.md:**
- Текущее состояние роботов.
- Тесты (walk-forward, Sharpe, WR).
- Что не сделано.
- Фиксы и изменения.
- Ежедневные отчёты.

**Что читать первым:**
1. **README (этот файл)** — что такое FinLabPy, правила, доступы, ссылки.
2. **WORK_LOG.md** — что происходит сейчас (роботы, тесты, задачи).

**Ссылки (raw с commit hash — без кэша):**
- README: `https://raw.githubusercontent.com/ArchakovBullet/supercandles-data/master/README.md`
- WORK_LOG: `https://raw.githubusercontent.com/ArchakovBullet/supercandles-data/master/WORK_LOG.md`

**Альтернативные URL (наш сервер, без CDN-кэша):**
- http://91.132.188.99:8888/README.md
- http://91.132.188.99:8888/WORK_LOG.md

---

## 0. Идеология проекта: подход Джима Саймонса

**FinLabPy — количественная торговля в духе Renaissance Technologies.**

Принципы Джима Саймонса (Medallion Fund: ~66% годовых, 30+ лет):
1. **Данные — прежде всего.** Свежесть критична.
2. **Статистика, а не интуиция.** WR, PnL, просадка — основа решений.
3. **Системность и повторяемость.** Один алгоритм — один результат.
4. **Много маленьких ставок.** Диверсификация.
5. **Контроль риска.** Стопы, лимиты, фильтры.
6. **Постоянное улучшение.** Анализ каждой сделки.
7. **Наука, а не религия.** Гипотезы проверяются. Если не работает — отбрасываем.
8. **Walk-forward обязателен.** Без него — Sharpe завышен в 3–4 раза.
9. **Осторожно с p-hacking.** 20+ комбинаций — переобучение.

---

## 1. Доступы

- **Сервер:** root@91.132.188.99 (Ubuntu 24.04, Python 3.12).
- **Рабочая директория:** `/root/finlab`.
- **VS Code:** Локальный VS Code + Remote-SSH (пароль запрашивается при подключении).
- **Дашборд (Streamlit):** http://91.132.188.99:8501 (требует SSH-туннель).
- **HTTP-сервер (WORK_LOG, README):** http://91.132.188.99:8888.
- **Токены:** `/root/finlab/keyring_pass.cfg`.

---

## 2. Архитектура

### Роботы (4 активных)

**Активные (systemd):**
- `finlab-pairs` — v1 (pairs_robot.py, M10/H4, entry_z=2.5, окно 07:00–23:00).
- `finlab-pairs-v2` — v2 (pairs_robot_v2.py, 8 пар, M10=1.8, окно 07:00–23:00).
- `finlab-pairs-v3` — v3 (pairs_robot_v3.py, 4 H4-пары, Кальман, окно 07:00–23:00).
- `finlab-index-robot-v1` — index_v1 (index_robot_v1.py, SBER/GAZP, D1, divergence).

**DEAD (masked):**
- `finlab-robot` — старый pairs_robot.
- `finlab-stocks-robot` — старый stocks.
- `finlab-futures-robot` — старый futures.
- `finlab-futures-baseline` — baseline.

**Детали (параметры, Sharpe, состояние) — в WORK_LOG.**

### Дашборд

- **Файл:** `finlab_dashboard/app_v2.py`.
- **Systemd:** `finlab-dashboard.service`.
- **Порт:** 8501.
- **Табы:** Обзор, Парная (DEAD), Робот акций, Робот фьючерсов (v1), Робот фьючерсов (v2).
- **Описание:** `finlab_dashboard/README.md`.

### Инфраструктура

- `finlab-files.service` — HTTP-сервер (serve_utf8.py, порт 8888).
- `finlab-dashboard.service` — Streamlit (порт 8501).
- Cron — сборщики данных (TradeStats, FutOI, MegaAlerts, HI2, SuperCandles, Candles, Funding, RVI, Sector indices, tinvest per-tf). Восстановлен 23.12.2026: снапшот — kb/crontab.txt (коммитится в git), автоснапшот ежечасно. Правка crontab — только через временный файл с проверкой wc -l до установки.

### Данные

**Источники (Parquet):**
- **TradeStats** (`data/tradestats/*.parquet`).
- **FutOI** (`data/futoi_1h/futoi_1h.parquet`).
- **MegaAlerts** (`data/mega_alerts/*.parquet`).
- **HI2** (`data/hi2/hi2_daily.parquet`).
- **SuperCandles** (`data/supercandles/*.parquet`).
- **Candles** (`data/candles/*_{D1,H1,M10,H4}.parquet`).
- **Funding** (`data/funding/funding.parquet`).
- **Sector indices** (`data/sector_indices/*.parquet`).
- **LQDT** — бенчмарк (~16–17% годовых).

---

## 3. Правила (для AI)

1. **Обращение:** «Напарник».
2. **WORK_LOG** — в `.gitignore` → `git add -f`.
3. **Запись в WORK_LOG** — через `cat >>` (В КОНЕЦ).
4. **После WORK_LOG** — commit + push в `origin` (remote diary удалён 29.12 как ненужный).
5. **Не патчить Python** через sed — только `text.replace`.
6. **keyring_pass.cfg** — только Python-скриптом.
7. **Схемы БД:** `positions` / `futures_positions` / `stock_positions` / `algopack_positions`.
8. **`systemctl stop` НЕ закрывает позиции.**
9. **disabled ≠ masked** — робот только masked.
10. **Комиссия 0.28%** (0.14% × 2).
11. **Бенчмарк — LQDT** (~16–17% годовых).
12. **Формат ответа:** 1) Проблема, 2) Рекомендация, 3) Команды, 4) Дальнейший план, 5) Ожидаемый результат.
13. **Не трогать v2** (сравнительный эксперимент).
14. **README — стабильный. WORK_LOG — живой.**
15. **Каждую пятницу** — системный аудит сборщиков/агрегаторов: `scripts/system_audit.sh` + `scripts/check_futoi_freshness.py`. Цель: не пропустить деградацию данных.
16. **Правки crontab** — только через временный файл с проверкой `wc -l` ДО установки. Никогда — через трубу с sed/crontab - (инцидент 23.12).

---

## 4. Ключевые файлы

**Роботы:**
- `robots/futures_algopack_robot.py` (v1)
- `robots/futures_algopack_robot_v2.py` (v2)
- `robots/tradestats_stocks_robot.py` (stocks)
- `robots/pairs_robot.py` (DEAD)

**Индикаторы:**
- `FinLabPy/My_Indicators/algopack_signals.py` (фьючерсы)
- `FinLabPy/My_Indicators/tradestats_signals.py` (акции)

**Дашборд:**
- `finlab_dashboard/app_v2.py`

**Скрипты:**
- `scripts/audit_quarantine.py`
- `scripts/check_futoi_freshness.py`
- `scripts/system_audit.sh`
- `scripts/update_new_chat_template.sh`

**Документация:**
- `README.md` (этот файл).
- `WORK_LOG.md` (живая история).
- `IDEAS.md` (карта идей).
- `MIGRATION_SUMMARY.md` (архив).
- `finlab-dashboard/README.md` (дашборд).

---

## 5. Ссылки

- **GitHub (supercandles-data):** https://github.com/ArchakovBullet/supercandles-data
- ~~GitHub (finlab-diary)~~ — удалён 29.12.2026 как ненужный.

---

**Конец паспорта. Живая история — в WORK_LOG.md.**



## 8. База знаний Open WebUI (OWUI) — ОТКЛЮЧЕНА 23.12.2026

**Неактуально до обратного включения.** Cron-строки owui закомментированы в crontab. Ниже — исходная инструкция для восстановления.

**Назначение:** чтобы DeepSeek/Gemini/Claude видели актуальные файлы проекта (WORK_LOG, конфиги, скрипты) и отвечали по ним.

### Как загружать файлы в базу знаний

**Источник:** /root/finlab/kb/ — симлинки на нужные файлы (README, WORK_LOG, IDEAS, ai_context, конфиги, административные скрипты).

**Загрузка через API (надёжно, вручную):**
curl -s -X POST -H "Authorization: Bearer $OWUI_API_KEY" -F "file=@/root/finlab/kb/<файл>" -F 'metadata={"knowledge_id": "<KB_ID>"}' http://localhost:3000/api/v1/files/

- $OWUI_API_KEY — ключ из /root/.config/oikb/config.yaml (права 600).
- <KB_ID> — be6bdcd5-91ab-42b7-8fc8-aeae2873a3c1 (FinLab Project).
- После загрузки — подождать 60 сек (обработка embedding).
- Проверка: curl -s -H "Authorization: Bearer $OWUI_API_KEY" "http://localhost:3000/api/v1/knowledge/<KB_ID>/files?limit=500"

**Автосинхронизация:** oikb watch (systemd finlab-oikb-watch) — следит за /root/finlab/kb/, синхронизирует изменения. Нюанс: watch не всегда подхватывает новые файлы — при добавлении новых файлов загружать вручную через API.

**Что загружено (24 файла):** README, WORK_LOG, IDEAS, ai_context, pairs_config (v1/v2/v3), tickers_config, contract_cache, dashboard_README, crontab.txt, административные скрипты (check_memory, check_collector_logs, check_data_freshness, system_audit, check_futoi_freshness, check_contract_changes, check_worklog_size, cleanup_logs, cleanup_old_data, update_last_tradedate, ai_daily_report, ai_weekly_report, validate_crontab).

### Важное для AI

- База знаний — «снимок». oikb watch обновляет WORK_LOG/конфиги автоматически (при изменении файлов в kb/). Но новые файлы — загружать вручную через API.
- Не загружать в базу: venv/, data/, .git/, logs/, backups/, robots/*.py (большие), FinLabPy/ (библиотека), *.db, *.parquet.
- API-ключ — в /root/.config/oikb/config.yaml (права 600). Не коммитить в git.
- KB_ID — be6bdcd5-91ab-42b7-8fc8-aeae2873a3c1 (FinLab Project).


## 9. Автокоммит и автопуш (cron)

- Скрипт: scripts/auto_commit_push.sh (git add -A → commit → push origin master).
- Cron: */15 * * * * (каждые 15 минут).
- Лог: logs/auto_commit_push.log.
- Назначение: автоматически сохранять изменения (candles, contract_cache, WORK_LOG и т.п.) без ручного коммита.


## 10. AI-анализ Algopack (IMOEXF, CNYRUBF)

- Скрипт: scripts/ai_algopack_analysis.py — свободный AI-анализ Algopack по IMOEXF и CNYRUBF (FutOI, HI2, MegaAlerts, TradeStats, SuperCandles, RVI).
- Cron: 0 */4 * * * (каждые 4 часа).
- Лог: logs/ai_algopack_cron.log, ответы: logs/ai_algopack/YYYYMMDD_HHMM.md.
- Промпт: свободный (сигнал LONG/SHORT/нет, сила, уверенность, одна гипотеза).
- Важно: SuperCandles — ТОЛЬКО по акциям (не по фьючерсам). TradeStats — tail(3) в промпте (не вся история).
