
## 2026-12-03 — ВОССТАНОВЛЕНИЕ СБОРЩИКОВ ДАННЫХ И НАСТРОЙКА CRON

**Контекст:** Продолжение восстановления после атаки Beget. Сервер FirstVDS (91.132.188.99).

**Что сделано:**
1. **Crontab:** Установлен `crontab_20260927.txt` (полный набор сборщиков, агрегаторов и пушей в GitHub).
2. **SSL-сертификат MOEX:** Добавлен корневой сертификат **Russian Trusted Root CA** в `/usr/local/share/ca-certificates/` — исправлена ошибка `CERTIFICATE_VERIFY_FAILED` при обращении к `iss.moex.com`.
3. **Сборщики (ручной запуск):**
   - ✅ `candles_collector.py` — 569 132 свечи (M10/H1/D1, все тикеры)
   - ✅ `futoi_collector.py` — 179 016 записей FutOI
   - ✅ `supercandles_collector.py` — данные по акциям
   - ✅ `tradestats_collector.py` — данные TradeStats
   - ✅ `funding_collector.py` — funding.parquet
   - ✅ `hi2_collector.py` — 54 445 записей, 230 тикеров, агрегировано до дневных
   - ✅ `futures_h4_aggregator.py` — агрегация фьючерсов в H4
4. **scikit-learn:** Зафиксирована версия 1.8.0 — устранён `InconsistentVersionWarning` (LogisticRegression/StandardScaler).
5. **Парные роботы:** Перезапущены `finlab-pairs`, `finlab-pairs-v2`, `finlab-pairs-v3`. Работают без ошибок.

**Текущий статус:**
- Все сборщики запущены, данные обновляются.
- Crontab активен — сборщики будут обновляться по расписанию (свечи каждые 10 мин, FutOI/SuperCandles каждый час, HI2/Funding/TradeStats раз в день).
- Роботы видят свежие данные (после перезапуска в 13:27).

**Следующие шаги:**
1. Подключить уведомления в VK.
2. Восстановить ежедневные и еженедельные AI-отчёты.
3. Проверить дашборд через 24 часа.

## 2026-12-03 — ВОССТАНОВЛЕНИЕ СБОРЩИКОВ ДАННЫХ И НАСТРОЙКА CRON

**Контекст:** Продолжение восстановления после атаки Beget. Сервер FirstVDS (91.132.188.99).

**Что сделано:**
1. **Crontab:** Установлен `crontab_20260927.txt` (полный набор сборщиков, агрегаторов и пушей в GitHub).
2. **SSL-сертификат MOEX:** Добавлен корневой сертификат **Russian Trusted Root CA** в `/usr/local/share/ca-certificates/` — исправлена ошибка `CERTIFICATE_VERIFY_FAILED`.
3. **Сборщики (ручной запуск):**
   - ✅ `candles_collector.py` — 569 132 свечи (M10/H1/D1, все тикеры)
   - ✅ `futoi_collector.py` — 179 016 записей FutOI
   - ✅ `supercandles_collector.py` — данные по акциям
   - ✅ `tradestats_collector.py` — данные TradeStats
   - ✅ `funding_collector.py` — funding.parquet
   - ✅ `hi2_collector.py` — 54 445 записей, 230 тикеров, агрегировано до дневных
   - ✅ `futures_h4_aggregator.py` — агрегация фьючерсов в H4
4. **scikit-learn:** Зафиксирована версия 1.8.0 — устранён `InconsistentVersionWarning`.
5. **Парные роботы:** Перезапущены `finlab-pairs`, `finlab-pairs-v2`, `finlab-pairs-v3`. Работают без ошибок.

**Текущий статус:**
- Все сборщики запущены, данные обновляются.
- Crontab активен — сборщики будут обновляться по расписанию.
- Роботы видят свежие данные (после перезапуска в 13:27).

**Следующие шаги:**
1. Подключить уведомления в VK.
2. Восстановить ежедневные и еженедельные AI-отчёты.
3. Проверить дашборд через 24 часа.
