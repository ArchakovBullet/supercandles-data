# FinLab — WORK_LOG (живая история)

> **Архив:** [WORK_LOG_ARCHIVE_2026_10.md](archive/WORK_LOG_ARCHIVE_2026_10.md) — записи до 2026-11-17.

---

---

## 2026-11-17 — ВОССТАНОВЛЕНИЕ ПОСЛЕ АТАКИ BEGET: ПЕРЕЕЗД НА FIRSTVDS

**Контекст:** Сервер Beget (159.194.219.117) уничтожен кибератакой 02.11.2026. Бэкап VPS утерян (подтверждено поддержкой Beget). Данные (H4, логи, БД роботов) погибли. **Код и WORK_LOG сохранены в GitHub, локальные данные Bybit (OI, H1, funding) — на ПК.** Принято решение о развертывании на новом сервере.

**Новый сервер:**
- **Провайдер:** FirstVDS (VDS-KVM-NVMe-Форсаж-4.0).
- **IP:** `91.132.188.99` (хост `archakoffden.fvds.ru`).
- **ОС:** Ubuntu 24.04 LTS.
- **Параметры:** 2 ядра, 4 ГБ RAM, 40 ГБ NVMe.
- **Оплата:** Помесячно (2079 ₽/мес), с автобэкапами.

**Что сделано (пошагово):**
1. **Настроен SSH-доступ без пароля:** Проблема с кириллицей в пути Windows (`C:\Users\Денис`) решена переносом ключей в `C:\ssh_keys\` и созданием конфига.
2. **Установлен VS Code Server:** Работаем через туннель `https://vscode.dev/tunnel/archakoffdenfvdsru`.
3. **Склонирован проект:** `git clone` в `/root/finlab`.
4. **Залиты данные:** OI, H1, funding (через `scp`).
5. **Настроено окружение:** `venv`, установлены зависимости (Streamlit, TA-Lib, xgboost, sklearn, backtrader и др.).
6. **Запущен дашборд:** Streamlit работает как служба `systemd` (`finlab-dashboard.service`) на порту 8501. Автозапуск включен.
7. **Обход блокировок:** Из-за ограничений доступа к портам по IP (РКН) настроен SSH-туннель для локального просмотра дашборда (`http://localhost:8501`).

**Статус:** Дашборд работает 24/7. Роботы и сборщики пока не запущены (следующий шаг).

**Следующие шаги:**
1. Настроить `systemd` для роботов (pairs_robot, index_robot_v1 и др.).
2. Настроить `cron` для сборщиков (Bybit OI, H4).
3. Проверить работу роботов и сборщиков на новых данных.
4. Восстановить `check_robots_status.py` (мониторинг).

**Git:** Запись добавлена, готовится commit + push.

---

## 2026-11-18 — НАСТРОЙКА ИНФРАСТРУКТУРЫ ЗАВЕРШЕНА (Remote-SSH, README, Git)

**Контекст:** Продолжение восстановления после атаки Beget. Работаем на FirstVDS (91.132.188.99).

**Что сделано:**
1. **VS Code:** Полностью отказались от веб-версий (`code tunnel`, `serve-web`, `code-server`) из-за нестабильности и белых экранов. Перешли на **локальный VS Code + Remote-SSH** (самый надежный способ). Подключение к серверу работает.
2. **Настройки:** Восстановлены локальные настройки VS Code (вернули обычный цвет терминала). Для серверного терминала настроен отдельный золотистый цвет (через `~/.vscode-server/data/Machine/settings.json`).
3. **Инфраструктура (Systemd):**
   - `finlab-dashboard.service` — Streamlit (порт 8501), работает.
   - `finlab-files.service` — веб-сервер `serve_utf8.py` (порт 8888), раздает README/WORK_LOG/IDEAS в правильной кодировке UTF-8.
   - Прямой доступ по IP к этим портам работает (через файрвол `ufw`).
4. **Git:** Создан файл `serve_utf8.py`, удалена мусорная папка `~/`. Обновлен `README.md` (новый IP, Remote-SSH, дата, commit). Все изменения запушены в GitHub (`2b53813`).
5. **Ярлыки (Windows):** Работают ярлыки для доступа к README, WORK_LOG, IDEAS (через SSH-туннель) и Дашборду. Кэш браузера (`Ctrl+F5`) сбрасывается.

**Статус:** Инфраструктура готова. Роботы и ключи API — следующий шаг.

**Следующие шаги (19.11.2026):**
1. Создать `keyring_pass.cfg` с токенами MOEX и TINVEST.
2. Проверить работу робота `pairs_robot` (или `futures_algopack_robot`).
3. Настроить `cron` для сборщиков (OI, H4).

---

## 2026-12-02 — ЗАПУСК ПАРНЫХ РОБОТОВ (v1, v2, v3) + ИСПРАВЛЕНИЯ

**Контекст:** Продолжение восстановления после атаки Beget. Сервер FirstVDS (91.132.188.99).

**Что сделано:**
1. **Ключи MOEX:** Токен MOEX успешно записан в `keyring` через `scripts/fix_keyring_dup.py` (использован файловый бэкенд `keyrings.alt` для headless-сервера). Токен прочитан из `.env`.
2. **Дашборд:**
   - Исправлена ошибка `FileNotFoundError: 'systemctl'` (заменили на `/usr/bin/systemctl`).
   - Исправлена привязка к службам: `finlab-robot` → `finlab-pairs` (в коде `app_v2.py`).
   - Дашборд перезапущен, показывает всех роботов активными.
3. **Парные роботы (v1, v2, v3):**
   - Созданы службы `systemd`: `finlab-pairs`, `finlab-pairs-v2`, `finlab-pairs-v3`.
   - Исправлена схема БД (добавлены колонки `leg_a_ticker`, `leg_a_direction`, `leg_b_ticker`, `leg_b_direction`, `volume_a`, `volume_b`, `expiry_date_a`, `expiry_date_b` в базы `pairs_robot.db`, `pairs_robot_v2.db`, `pairs_robot_v3.db`).
   - Роботы разблокированы (`paused=False`), запущены как службы. Статус: `active (running)`.
4. **Дашборд:** показывает v1, v2, v3 как 🟢 «Робот работает».

**Текущий статус:**
- Все парные роботы работают в фоне 24/7.
- **Данные не собираются** (сборщики cron не настроены). Роботы не могут найти сигналы без свежих данных.

**Следующие шаги (03.12.2026):**
1. Настроить `cron` для сборщиков данных (свечи M10/H1/H4, FutOI, TradeStats и др.).
2. Проверить, что данные появляются в `data/`.
3. Убедиться, что роботы видят данные и начинают торговать.

---

## 2026-12-02 (вечер) — НАСТРОЙКА OPEN WEBUI + DEEPSEEK V4 FLASH

**Контекст:** Продолжение настройки AI-напарника. Ранее DeepSeek V3 не справился (выдумывал команды, не видел файлы). Переключились на DeepSeek V4 Flash.

**Что сделано:**
1. **Open WebUI:** Настроен на порту 3000 (Docker). Подключен к VseGPT API.
2. **База знаний (Knowledge):** Создана база `FinLab Project`. Синхронизирована с GitHub через `oikb`. Загружено 620 файлов (README, WORK_LOG, IDEAS, скрипты).
3. **Модель DeepSeek V4 Flash 284B:** Переключились с V3 на V4 Flash.
   - **Причина:** V3 не вызывал инструменты и выдумывал команды. V4 Flash лучше работает с кодом и инструментами (SWE-bench 88.8% против 62.8% у Gemini, Terminal-Bench 18.7% против 0.5%).
   - **Результат:** V4 Flash справился с тремя тестовыми вопросами (количество строк, цитата за 2 декабря, невыполненные задачи). Он **читает файлы** (через `view_file`), **находит точную информацию** и **выдает реальные команды** (например, `crontab /root/finlab/FinLabPy/FinLabPy/crontab_20260927.txt`).
4. **Системный промпт:** Обновлен. Включает правила: всегда вызывать инструменты поиска, не выдумывать команды, указывать даты из WORK_LOG.
5. **Настройки модели:** Включен режим `Native` для вызова функций. В «Возможностях» включены «Знания». В «Встроенных инструментах» включена «База знаний».

**Текущий статус:**
- Open WebUI работает, DeepSeek V4 Flash видит базу `FinLab Project` и корректно с ней взаимодействует.
- Модель готова к использованию как AI-напарник.

**Следующие шаги (03.12.2026):**
1. Запустить сборщики данных (crontab).
2. Проверить, что данные появляются в `data/`.
3. Убедиться, что роботы видят данные и начинают торговать.

---

## 2026-12-05 — инфраструктура: память, swap, index_robot_v1, дашборд

### Сделано
- **Open WebUI обновлён** до v0.13.5 (Docker, pull + recreate).
- **Лимит памяти Open WebUI**: 2 ГБ RAM / 3 ГБ RAM+swap (docker update).
- **Отключён Ollama** в Open WebUI — убрана переменная `OLLAMA_BASE_URL` из контейнера (ошибка подключения к host.docker.internal:11434 устранена).
- **Мониторинг памяти**: swappiness=30 → **10** (постоянно через /etc/sysctl.conf). Swap снизится.
- **Схема БД signals (v1/v2)**: создана таблица `signals`, исправлена колонка `timestamp` → `time` (ошибка `no such column: time` устранена).
- **Crontab AI-daily**: исправлено время `30 16` → `30 19` (отчёт приходит в 19:30 МСК, а не 16:30).
- **Робот индексный_v1** (index_robot_v1):
  - Создан systemd unit `finlab-index-robot-v1.service`, запущен (active, enabled).
  - Дашборд: добавлен 🟢/🟡/🔴 цветной индикатор статуса.
  - Кнопка «Стоп»: добавлен `disabled` и `systemctl stop` + закрытие открытых позиций в коде.
  - Пока «недостаточно данных для z-score» — D1 копится с 17.11, норм.
- **Инструмент FinLab Report Reader v3** (для авто-чтения отчётов моделью) — не заработал (платформа не поддерживает function calling для кастомных tool'ов). Работаем через `cat`.

### Техдолг
- `index_robot_v1` — через 1-2 месяца проверить z-score (когда накопится D1-история).
- Фикс: в контейнере осталась старая ошибка Ollama (с прошлой версии, безвредна).

### Следующее (06.12)
1. **Bybit**: добавить API-ключи (Bybit API Key, Secret) в `/root/finlab/.env`.
2. **Funding Paper (BTC), Funding Sim (BTC)** — роботы в разработке. После добавления ключей — создать systemd unit'ы, настроить, запустить.

### Git
- Коммит: будет после закрытия сессии.

---

## 2026-12-05 — фикс signals v1/v2 + DEAD_TICKERS + T-Invest

### Что сделано

**1. Починена схема signals [v1, v2]**
- В БД `pairs_robot.db` и `pairs_robot_v2.db` таблица `signals` имела старую схему (колонка `pair` вместо `pair_name`). Из-за этого `ai_data_context.py` падал с `no such column: pair_name`.
- Таблица пересоздана с правильной схемой (17 полей: `pair_name`, `base_pair`, `timeframe`, `time`, `z`, `corr`, `beta`, `spread_trend`, `signal_type`, `status`, `reason`, `ml_proba`, `entry_z_rule`, `exit_z_rule`, `price_a`, `price_b` + 3 индекса).
- В `init_db()` файлов `pairs_robot.py` и `pairs_robot_v2.py` добавлен `CREATE TABLE IF NOT EXISTS signals` — чтобы таблица создавалась при перезапуске.
- Бэкапы: `pairs_robot.py.bak_20261205_2005`, `pairs_robot_v2.py.bak_20261205_2005`.
- `py_compile OK`.

**2. Проверен статус роботов**
- systemd-юниты: `finlab-pairs` (v1), `finlab-pairs-v2` (v2), `finlab-pairs-v3` (v3) — все **active running** (с Dec04).
- `finlab-index-robot-v1` — **inactive dead** (выключен пользователем).
- Роботы живы, проблема «не проверялись ~24ч» была ложной тревогой.

**3. Подключён T-Invest API**
- Токен добавлен в `.env`.
- Установлена библиотека `tinvest` (3.0.5) — устарела.
- REST API T-Bank работает напрямую через `requests` (статус 200, 1909 акций, 619 фьючерсов).
- Создан `scripts/check_tinvest_instruments.py` — скрипт сверки инструментов.
- Выяснено: 10 живых тикеров (SBERF, GAZPF, EURRUBF, USDRUBF, GLDRUBF, CNYRUBF, IMOEXF, RGBIF, VGSB, MISB) не обновляются в D1 >39ч — вопрос к сборщику.

**4. Обновлён DEAD_TICKERS в ai_data_context.py**
- Расширен с 6 до 140 тикеров (реально мёртвые/делистинг, не используемые роботами).
- Бэкап: `ai_data_context.py.bak_20261205_2237`.
- Используемые тикеры (18 шт: BANE, BELU, BN, EURRUBF, GD, IMOEXF, LK, NB, PD, PT, SFIN, SH, SV, USDRUBF и др.) — **НЕ затронуты**.

**5. Автоматизация AI-отчёта**
- Отключена автоматизация «AI Daily Report — доставка напарнику» (не используется).

### Статус
- signals v1/v2: ✅ исправлено
- Роботы: ✅ работают
- D1 freshness: ✅ DEAD_TICKERS обновлён (132/293 свежих)
- T-Invest: ✅ подключён, API работает

### Git
- Изменены: `robots/pairs_robot.py`, `robots/pairs_robot_v2.py`, `scripts/ai_data_context.py`
- Новые: `scripts/check_tinvest_instruments.py`, `scripts/patch_signals_initdb.py`
- Следующее: commit + push

---

## 2026-12-05 (вечер) — НАСТРОЙКА OPEN WEBUI + DEEPSEEK V4 FLASH

**Контекст:** Продолжение настройки AI-напарника. Ранее DeepSeek V3 не справился (выдумывал команды, не видел файлы). Переключились на DeepSeek V4 Flash.

**Что сделано:**
1. **Open WebUI:** Переустановлен (слетел пароль). Настроен заново.
2. **Модель DeepSeek V4 Flash 284B:** Переключились с V3 на V4 Flash (через VseGPT).
   - **Результат:** V4 Flash справился с тестовыми вопросами (количество строк, цитата за 2 декабря, невыполненные задачи). Он **читает файлы** (через `view_file`), **находит точную информацию** и **выдает реальные команды** (например, `crontab /root/finlab/FinLabPy/FinLabPy/crontab_20260927.txt`).
3. **База знаний (Knowledge):** Создана база `FinLab Project`. Синхронизирована с GitHub через `oikb`. Загружено 620 файлов.
4. **Безопасность:** Обсуждён вопрос доступа модели к серверу. **Решение: не давать прямой SSH-доступ** (риск prompt injection). Модель работает как «мозг», исполнение — вручную.
5. **Память:** Swap используется на 35%. Отключены локальные ML-модели (`RAG_EMBEDDING_ENGINE=openai`). Установлен лимит памяти для контейнера (`--memory="1g"`).
6. **Запрос на апгрейд:** В поддержку FirstVDS отправлено письмо с просьбой увеличить RAM до 8 ГБ (текущий тариф `VDS-KVM-NVMe-Форсаж-4.0`).

**Текущий статус:**
- Open WebUI работает, DeepSeek V4 Flash корректно взаимодействует с базой знаний.
- Роботы (v1, v2, v3) работают в фоне.
- Ждём ответа от поддержки по апгрейду RAM.

---

## 2026-12-06 (вечер) — ПРОВЕРКА СБОРЩИКОВ ДАННЫХ + ИСПРАВЛЕНИЕ СПАМА В ЛОГАХ

**Контекст:** После weekly-отчёта (2026-W49) выявлены проблемы: спам в логах роботов, отсутствие данных за субботу.

**Что сделано:**
1. **Спам в логах:** Убран `print('⏸️ Неторговый день...')` в `pairs_robot.py`, `pairs_robot_v2.py`, `pairs_robot_v3.py` (заменен на `pass`). Роботы перезапущены. Спам исчез.
2. **Схема signals в v2:** Проверена — все колонки (`pair_name`, `time` и др.) на месте. Ошибка `no such column` была старой (до исправления схемы). v2 перезапущен, `updated` обновился на 2026-12-06 16:59:05.
3. **Сборщики данных:** Проверен `crontab -l` — все задачи на месте (FutOI, SuperCandles, HI2, Funding, свечи, TradeStats, MegaAlerts и т.д.). Cron активен.
4. **Ручной запуск сборщика свечей:** Выполнен `candles_collector.py` вручную. Собрано **21 новая свеча**. Это подтверждает, что скрипт работает и не блокируется по дням недели.
5. **index_robot_v1:** Выключен пользователем (нет истории 60 дней). Будет включен после накопления данных.

**Текущий статус:**
- Роботы (v1, v2, v3) работают, спам убран.
- Сборщики данных настроены и работают (cron активен).
- Open WebUI работает, DeepSeek V4 Flash корректно взаимодействует с базой знаний.
- Дашборд показывает всех роботов активными.

**Следующие шаги:**
1. Дождаться понедельника (07.12.2026) — проверить, что cron запускает сборщики автоматически, и роботы начинают торговать.
2. Проверить, что данные в `data/candles/` обновляются.
3. Если всё ок — роботы начнут торговать (при появлении сигналов).

---

## 2026-12-06 (вечер) — ПОДКЛЮЧЕНИЕ BYBIT API + ПРОВЕРКА ДАННЫХ

**Контекст:** Восстановление сбора данных с Bybit после переезда на новый сервер.

**Что сделано:**
1. **Ключи Bybit:** Получены API-ключи (Read-Only) в личном кабинете Bybit. Добавлены в `.env` как `BYBIT_API_KEY` и `BYBIT_API_SECRET`.
2. **Проверка сборщика:** Запущен `scripts/bybit_collector.py` вручную.
   - **BTCUSDT H4:** 10 000 строк, последняя свеча `2026-12-06 12:00:00`.
   - **ETHUSDT H4:** 10 000 строк, последняя свеча `2026-12-06 12:00:00`.
   - **SOLUSDT H4:** 10 000 строк, последняя свеча `2026-12-06 12:00:00`.
   - **M10:** пусто (Bybit не поддерживает M10, как и на Beget).
3. **Вывод:** Ключи Bybit работают, данные поступают. H4-свечи актуальны (последняя — сегодня, 6 декабря).

**Текущий статус:**
- Bybit API подключен, данные собираются.
- Роботы (v1, v2, v3) работают.
- Сборщики MOEX (cron) настроены и работают.
- Open WebUI работает (DeepSeek V4 Flash).

**Следующие шаги:**
1. Проверить, что в понедельник (07.12.2026) cron автоматически запускает сборщики MOEX и Bybit.
2. Убедиться, что роботы видят данные и начинают торговать (при появлении сигналов).

## 2026-12-06 — Daily Report
- PnL: X.XX ₽
- WR: XX%
- Сделок: X
- Вывод: ...

## 2026-12-07 — переход на восстановленный WORK_LOG

**Контекст:** Основной WORK_LOG (3 789 строк) переполнен и заархивирован. Актуальный — восстановленный файл (89 строк, с 2026-12-03).

**Что сделано:**
1. Основной WORK_LOG.md (3 789 строк) — заархивирован в `WORK_LOG_ARCHIVE_*.md`.
2. Восстановленный WORK_LOG.md (89 строк) — новый рабочий лог, записи с 2026-12-03.
3. В AI-память (напарник) внесено уточнение: при обращении к WORK_LOG использовать восстановленный файл.

**Статус:** ✅ WORK_LOG переведён на восстановленный лог. Полный архив доступен по ссылке.

---

## 2026-12-07 (вечер) — РЕШЕНА ПРОБЛЕМА С GITHUB (переход на SSH)

**Контекст:** В течение дня push в GitHub падал с ошибкой `Failed to connect to github.com port 443`. ВК-бот присылал ошибки в `push_*_cron.log`. Проблема была вызвана временной блокировкой HTTPS (порт 443) на уровне магистральных каналов (не на стороне сервера).

**Что сделано:**
1. **Диагностика:** `ping` до GitHub работал, HTTP (порт 80) работал, но HTTPS (443) и SSH (22) зависали на этапе TCP-соединения. `curl -v https://github.com` показывал `Trying 140.82.121.3:443...` и зависал.
2. **Попытка обхода:** Сгенерирован SSH-ключ на сервере (`id_ed25519_github`), добавлен в GitHub (Settings → SSH and GPG keys).
3. **Настройка Git:** Настроен `core.sshCommand` для явного использования ключа: `git config --global core.sshCommand "ssh -i ~/.ssh/id_ed25519_github"`.
4. **Переключение remote:** `git remote set-url origin git@github.com:ArchakovBullet/supercandles-data.git`.
5. **Проверка:** `ssh -T git@github.com` — успешно (`Hi ArchakovBullet! You've successfully authenticated`).
6. **Push:** `git push origin master` — успешно (коммит `5b8dfe9`, `master -> master`).

**Текущий статус:**
- Push в GitHub работает через SSH (порт 22), стабильно.
- Все изменения (логи, скрипты) закоммичены и запушены.
- ВК-бот больше не будет присылать ошибки `push_*_cron.log`, так как push-скрипты теперь используют SSH.

**Примечание:** Проблема с HTTPS (443) была временной (сетевая блокировка). SSH (22) работает стабильно, поэтому мы переключились на него.

**Следующие шаги:**
1. Проверить, что cron-задачи push-скриптов работают через SSH (запустятся автоматически).
2. Продолжить работу над роботами и сборщиками.

---

## 2026-12-07 (поздний вечер) — АПГРЕЙД RAM ДО 8 ГБ + ПРОВЕРКА СЛУЖБ

**Контекст:** Завершение эпопеи с памятью и сетью.

**Что сделано:**
1. **Апгрейд RAM:** В панели FirstVDS увеличен объём оперативной памяти с 4 ГБ до **8 ГБ** (дополнительно 6 ГБ за 780 ₽/мес). Итоговая стоимость сервера: **2599 ₽/мес**. Сервер перезагружен, изменения применились.
2. **Проверка памяти:** `free -h` показывает **7.7 GiB** (всего), использовано 1.8 GiB, доступно 5.9 GiB. **Swap используется всего 491 MiB** (было 1.1 GiB). Проблема с нехваткой памяти решена.
3. **Проверка служб:**
   - `finlab-pairs` (v1) — `active (running)`, 153 МБ.
   - `finlab-pairs-v2` — `active (running)`, 160 МБ.
   - `finlab-pairs-v3` — `active (running)`, 24 МБ.
   - `finlab-dashboard` — `active (running)`, 5 МБ.
   - Все службы работают стабильно.

**Текущий статус:**
- Сервер: 8 ГБ RAM, 2 ядра, 40 ГБ NVMe.
- Память: с запасом, swap почти не используется.
- Роботы (v1, v2, v3) и дашборд работают.
- Push в GitHub работает через SSH (стабильно).
- Open WebUI работает (DeepSeek V4 Flash).

**Следующие шаги (08.12.2026):**
1. Проверить, что cron-задачи push-скриптов работают через SSH (запустятся автоматически).
2. Продолжить работу над роботами и сборщиками.
3. Проверить, что ВК-бот больше не присылает ошибки push.

2026-12-16 — АУДИТ ПОСЛЕ ПОНЕДЕЛЬНИКА: SSH REMOTE, PUSH DATA, KEYRING, .GITIGNORE
Контекст: Плановая проверка после переключения на SSH (07.12) и запуска сборщиков. Выявлены и исправлены несколько багов.

Что сделано:
- SSH remote: /root/finlab переключён на git@github.com:ArchakovBullet/supercandles-data.git. Ключ id_ed25519_github работает (ssh -T → Hi ArchakovBullet!).
- push_supercandles_data.sh: удалена строка git remote set-url https://... (перезаписывала remote на HTTPS при каждом запуске).
- push_futoi_data.sh: переписан на SSH + clone /root/futoi-data. FutOI push работает (469b334).
- push_candles_data.sh / push_supercandles_data.sh: реально запушили данные (e06b7ed — 1041 candles, 13e9ca8 — 133 supercandles). Ранее были no-op из-за data/ в .gitignore.
- .gitignore: data/ → data/* + !data/candles/ + !data/supercandles/ + !data/candles/*.parquet + !data/supercandles/*.parquet. logs/*.json добавлены в ignore, 4 state-файла убраны из индекса (git rm --cached).
- keyring_pass.cfg: удалён дубль token0 (configparser больше не падает с DuplicateOptionError). MOEXPy: [token0, en3].
- check_collector_logs.py: добавлен r'modified:' в IGNORE_PATTERNS (git status lines больше не алертят).
- v1 H4: H4/D1 не тронуты (0 modified), v1 не пострадает. Проверка is_tf_fresh(H4) после 20:00 — см. отдельную запись.

Статус:
- SSH remote: ✅
- push candles/supercandles/futoi: ✅
- keyring dedup: ✅
- .gitignore: ✅
- check_collector_logs: ✅
- candles modified (235: 214 M10 + 21 H1): штатно, cron закоммитит завтра в 18:00. H4/D1 — 0 modified.
- v1 H4 после 20:00: [RESULT — вставить после проверки]

Git: коммиты 3931c28, becc36c, e06b7ed, 13e9ca8, 469b334 (futoi-data).

2026-12-16 (вечер) — РАЗБОР ОТЧЁТОВ W50/DAILY: FRESHNESS, EXPIRY, BANE-BN
Контекст: Разбор Weekly W50 и Daily 15.12. Выявлены особенности, не баги.

Что выяснено:
- BN, NB, GD, SV — ФЬЮЧЕРСЫ (не акции). Пары BANE-BN_M10, BELU-NB_M10 — «акция + фьючерс».
- is_expiring_soon для BN/NB — КОРРЕКТНО (фьючерс экспирится 17.12, days_left=1 <= 2 → блокировка входа). НЕ баг, а дизайн.
- BANE-BN_M10: enabled=True, best_params entry_z=1.8, last_optimized=2026-08-23 (4 мес без переоптимизации). Кандидат на WF.
- get_freshness (ai_data_context.py): считал по mtime, total включал DEAD_TICKERS. Исправлено: считает по `end`, total без DEAD.
- Freshness после фикса: M10 150/153 (было 150/293), oldest по end ~362ч (UT). Stale M10 по end = 11 (7 dead + 4 alive: UT, TORS, I2, BY).
- Stale D1 по end = 10 (UT, HK, TO, SD, CF, I2, JD, KZ, OG, BY). Аналогично M10.
- index_v1 — выключен пользователем (Стоп). divergence/z=null не анализируем.
- trades_history пуст — следствие: M10-пары блокируются по expiry фьючерса, H4-пары — z/corr не дотягивают. Рынок, не баг.

Статус:
- is_expiring_soon: ✅ корректен (не баг)
- get_freshness: ✅ исправлен (по end, total без DEAD)
- index_v1: ⏸️ выключен пользователем
- BANE-BN_M10: ⚠️ last_optimized 23.08 — кандидат на WF (не трогать без WF)
- trades_history: пуст (рынок)

2026-12-16 (вечер) — INDEX_V1: КНОПКА «СТАРТ» В ДАШБОРДЕ НЕ ЗАПУСКАЛА РОБОТА
Контекст: index_v1 был inactive (dead) с 05.12. Кнопка «Старт» в дашборде не запускала.

Что выяснено:
- Кнопка «Старт» (app_v2.py, ~6219) только писала RESUME в robot_command_index_v1.txt, но НЕ вызывала systemctl start. Робот inactive — файл-команду не читает → не запускается.
- Кнопка «Стоп» (6231) — корректна: STOP + systemctl stop.
- Кнопка «Пауза» (6225) — корректна: PAUSE (робот жив, читает файл).
- Робот запущен вручную: systemctl start finlab-index-robot-v1 → active (running), paused=false.
- Лог: SBER/GAZP: недостаточно данных для z-score (D1-история < 60 дней) — ожидаемо, сделок нет.

Фикс:
- Кнопка «Старт»: добавлен systemctl start finlab-index-robot-v1 (если not running) + RESUME.
- Дашборд перезапущен.

Статус:
- index_v1: ✅ active (running), paused=false
- Кнопка «Старт»: ✅ исправлена (systemctl start + RESUME)
- z-score: ⏳ D1-история < 60 дней (ожидаемо)

2026-12-16 (поздний вечер) — ПЛАН МИГРАЦИИ НА BEGET VPS-8 (дедлайн ~7 января 2027)
Контекст: FirstVDS с 1 января 2027 повышает цены на ~30% (2 599 → ~3 379 ₽/мес). Баланс 2 183 ₽, автоплатёж отключён. Дедлайн — ~7 января 2027.

Целевой сервер: Beget VPS-8 (4 ядра / 8 ГБ / 80 ГБ NVMe) — 1 490 ₽/мес + IPv4 150 ₽/мес = ~1 640 ₽/мес.
- Локации: Москва, Санкт-Петербург.
- Бесплатные автоматические файловые бэкапы (раз в 3–4 дня, другой ДЦ).
- Снапшоты: 5 ₽/ГБ/мес (полная копия диска, хранится вечно).
- Экономия vs FirstVDS: ~1 739 ₽/мес (≈20 868 ₽/год) + вдвое больше ядер и диска.

План миграции (начало — 17.12.2026):
1. Парашют (до миграции): проверить, что SQLite роботов, конфиги, WORK_LOG — в GitHub. Настроить cron-экспорт БД (sqlite3 .backup → git push).
2. Заказать Beget VPS-8 (4/8/80, ~1 640 ₽/мес с IP). Проверить цену в конфигураторе.
3. Перенести данные: rsync/scp с FirstVDS на Beget (код, данные, БД, логи, конфиги).
4. Настроить systemd/cron: роботы (pairs v1/v2/v3, index_v1), дашборд, сборщики, push-скрипты, Open WebUI.
5. Проверить роботов: запустить, убедиться, что данные собираются, роботы видят свежие данные.
6. Переключить IP/DNS (если где-то захардкожен).
7. Отключить FirstVDS после успешной миграции.

Парашют на Beget:
- Бесплатные файловые бэкапы (3–4 дня, ~36–48 дней хранения, другой ДЦ).
- Снапшоты (5 ₽/ГБ/мес) перед важными изменениями.
- Своя копия в GitHub (SQLite, конфиги, WORK_LOG) — главный парашют, не зависящий от Beget.

Статус: миграция отложена на 17.12.2026 (решение пользователя). Дедлайн — ~7 января 2027.

2026-12-17 — НАСТРОЕНА БАЗА ЗНАНИЙ OPEN WEBUI (oikb)
Контекст: DeepSeek не видел записи WORK_LOG за 16.12 — база знаний не синхронизирована.

Что сделано:
- API Keys включены, новый ключ sk-1c18... (работает, curl → 200).
- oikb config: ключ в /root/.config/oikb/config.yaml (600), история терминала очищена.
- База знаний "FinLab Project" (ID be6bdcd5-91ab-42b7-8fc8-aeae2873a3c1) очищена (reset).
- Загружены: scripts/ (198 файлов), WORKLOG.md, README.md, IDEAS.md (копии в scripts/).
- total: 30, pending: 0.
- Настроена автосинхронизация (cron: oikb sync ./scripts каждый час).
- DeepSeek видит все 4 записи за 16.12.2026.

Статус:
- База знаний: ✅ WORKLOG, README, IDEAS, scripts/ (30 файлов)
- DeepSeek: ✅ видит записи 16.12
- Автосинхронизация: ✅ cron

2026-12-17 (вечер) — T-INVEST COLLECTOR: СВЕЧИ ОТ T-ИНВЕСТИЦИЙ
Контекст: роботы на MOEX используют data/candles/ (MOEX ISS). T-Invest — свежее, без stale.

Что сделано:
- Установлен t-tech-investments 1.51.0 (tinkoff-investments заблокирован в PyPI).
- Создан FinLabPy/DataCollectors/tinvest_candles_collector.py:
  - Маппинг: акции → FIGI (137/138, PIKK отсутствует), фьючерсы → {code}_SPBFUT (contract_cache.json).
  - Инкрементальный кэш (последняя end из parquet).
  - Конвертер: Quotation → float, time UTC → begin/end МСК, формат как candles_collector.py.
  - VK-уведомления при ошибках (время, тикер, ТФ, ошибка) с дедупликацией.
  - Пауза 0.1с (обход лимита 600/мин).
- Фикс D1: приведение begin/end к datetime64[ns] (устранена Expected bytes, got Timestamp).
- RVI: используется в futures_algopack_robot_v2 (DEAD) и tradestats_stocks_robot (DEAD). Активные pairs v1/v2/v3 RVI не используют — оставляем.

Статус:
- tinvest_candles_collector.py: ✅ работает (M10/H1/H4/D1, акции + фьючерсы)
- D1 ошибка: ✅ исправлена
- RESOURCE_EXHAUSTED: ✅ обход (пауза)
- RVI: ✅ не используется активными роботами

Cron: */10 7-20 * * * — tinvest_candles_collector.py (candles_collector.py — fallback, закомментирован).

2026-12-17 (вечер) — T-INVEST COLLECTOR: ФИНАЛЬНЫЕ ФИКСЫ
Контекст: T-Invest collector запущен, выявлены и исправлены ошибки.

Что исправлено:
- 'begin' KeyError (BY, CS, H4): старый parquet без begin/end — перезаписывается.
- NOT_FOUND 50002 (TR): TR — фьючерс, которого нет в T-Invest (есть только TRXUSDF/TRXUSDperpA). Исключён из маппинга.
- Контракты: обновлён contract_cache.json (GDH7, SVZ6, NBZ6, PDH7, BNH7, PTH7, LKH7) — ближайший/следующий по экспирации.
- NOT_FOUND: логируется тикер + skip (не спам VK).
- Роботы: pairs_robot (v1) видит свежие данные (is_tf_fresh M10 → True). Фильтры time/new_contract блокируют вход (норма).

Статус:
- tinvest_candles_collector.py: ✅ работает (M10/H1/H4/D1, акции + фьючерсы)
- TR: ✅ исключён (нет в T-Invest)
- NOT_FOUND: ✅ skip (не спам)
- Контракты: ✅ обновлены
- Роботы: ✅ видят свежие данные T-Invest

2026-12-17 (вечер) — INDEX_V1: ЗАГРУЖЕНА D1-ИСТОРИЯ, Z-SCORE РАБОТАЕТ
Контекст: index_v1 писал «недостаточно данных для z-score» (D1-история 43 строки < 60).

Что сделано:
- Загружена D1-история из T-Invest: SBER 1891 строк (2020–2026), GAZP 1891, MOEXFN 898 (2023–2026).
- index_v1 перезапущен — z-score считается: SBER z=-1.21 (divergence=False), GAZP z=-0.99 (divergence=True).
- Вход не происходит: GAZP |z|=0.99 < min_entry_z=1.0 (не дотянул), SBER divergence=False.
- Робот работает корректно — ждём, когда z дойдёт до порога.

Статус:
- D1-история: ✅ загружена (SBER/GAZP 1891, MOEXFN 898)
- index_v1: ✅ z-score считается, divergence определяется
- Вход: ⏳ ждём |z| >= 1.0 при divergence=True

2026-12-18 — NB -> NBISF (вечный контракт) + WARNING «старый parquet» разово
Контекст: NB (фьючерс) был stale (17.12), NBZ6 истёк (18.12) → NOT_FOUND → skip.

Что сделано:
- contract_cache.json: NB → NBISF (вечный контракт, T-Invest отдаёт M10/H1/H4/D1).
- NB M10: +88 (total 2190), last end 18.12 18:10 — свежий.
- WARNING «старый parquet без begin/end» — 151 раз 18.12 17:51 (первый запуск после H4→T-Invest). После — WARNING нет (всё перезаписано). Это норма, не баг.

Статус:
- NB: ✅ NBISF, свежий (18.12 18:10)
- WARNING: ✅ разово (перезапись H4)

2026-12-18 — БАЗА ЗНАНИЙ OPEN WEBUI: ТОЛЬКО 3 ФАЙЛА (README, WORKLOG, IDEAS)
Контекст: oikb sync заливал 201 файл (scripts/ + мусор). Нужно только 3 файла.

Что сделано:
- oikb reset (база пуста).
- Загрузка через API: POST /api/v1/files/ с metadata={"knowledge_id": "..."} — 3 файла (README, WORKLOG, IDEAS).
- oikb sync в cron — закомментирован (чтобы снова не залил 201 файл).
- В базе: total 3 (IDEAS.md, WORK_LOG.md, README.md).

Статус:
- База знаний: ✅ 3 файла (README, WORKLOG, IDEAS)
- oikb sync: ⏸️ закомментирован в cron


2026-12-19 — ОБНОВЛЕНИЕ OPEN WEBUI: v0.14.3
Контекст: Open WebUI показывал «Новая версия v0.14.3 доступна».

Что сделано:
- Бэкап volume open-webui (2.7 ГБ) → /root/backups/openwebui-20261218.tar.gz.
- WEBUI_SECRET_KEY сохранён (1fd68b1d...), передан в контейнер.
- Docker: stop → rm → pull v0.14.3 → run (volume open-webui, ключ).
- Миграции БД (alembic) прошли без ошибок.
- Контейнер: v0.14.3, healthy, логи без error.

Статус:
- Open WebUI: ✅ v0.14.3 (healthy)
- Данные: ✅ volume на месте (чаты, модель, база знаний)
- Бэкап: ✅ /root/backups/openwebui-20261218.tar.gz (2.7 ГБ)

2026-12-19 — ОЧИСТКА ДИСКА: 3.4 ГБ → 13 ГБ СВОБОДНО
Контекст: VK-бот: «Диск заполнен на 90.5% (35.6GB из 39.3GB)».

Что сделано:
- Удалён бэкап Open WebUI (/root/backups/openwebui-20261218.tar.gz, 2.7 ГБ) — обновление прошло.
- Удалены старые логи candles_collector (2026-12-12..17, ~65 МБ).
- Journald: vacuum-size=200M — освобождено 447 МБ.
- Диск: 25G/40G (66%), 13 ГБ свободно (было 3.4 ГБ).

Статус:
- Диск: ✅ 66% (13 ГБ свободно)
- Бэкап Open WebUI: ✅ удалён (обновление прошло)
- Логи candles: ✅ старые удалены
- Journald: ✅ 200 МБ

2026-12-19 — PUSH CANDLES/SUPERCANDLES КАЖДЫЙ ЧАС (файлы не висят)
Контекст: data/candles/* и data/supercandles/* висели modified 24ч (push раз в день). T-Invest собирает каждые 10 мин.

Что сделано:
- push_candles_data.sh — добавлен в cron каждый час (5 * * * *).
- push_supercandles_data.sh — добавлен в cron каждый час (35 * * * *).
- Проверено: push работает (234 files changed, 115 files changed), git status после push — пусто.
- .gitignore: kb/ (симлинки oikb watch), push_candles_data.sh: contract_cache.

Статус:
- push candles/supercandles: ✅ каждый час (файлы modified максимум 1 час)
- git status: ✅ чистый (кроме data/candles/supercandles — push каждый час)

2026-12-19 — БАЗА ЗНАНИЙ OWUI: 11 ФАЙЛОВ (README, WORKLOG, IDEAS, AI_CONTEXT, КОНФИГИ)
Контекст: oikb watch не подхватил новые файлы (8 added в dry-run, но в базе — 4). Загрузили вручную через API.

Что сделано:
- Удалён дубликат crontab.txt (f2804677).
- Загружены через API (POST /api/v1/files/ с knowledge_id): ai_context.md, contract_cache.json, dashboard_README.md, pairs_config.json, pairs_config_v2.json, pairs_config_v3.json, tickers_config.json.
- В базе: 11 файлов (README, WORK_LOG, IDEAS, ai_context, 3 pairs_config, tickers_config, contract_cache, dashboard_README, crontab.txt).
- oikb watch — не подхватил новые файлы (баг/особенность), загрузили вручную.

Статус:
- База знаний: ✅ 11 файлов
- oikb watch: ⚠️ не подхватил новые (загружено вручную)

2026-12-19 — WORK_LOG В OWUI: АВТОЗАГРУЗКА ЧЕРЕЗ API (CRON */5)
Контекст: oikb watch удалял WORK_LOG при изменении (incremental sync). Убрали WORK_LOG из kb/, загружаем через API.

Что сделано:
- rm /root/finlab/kb/WORK_LOG.md (watch не трогает WORK_LOG).
- systemctl restart finlab-oikb-watch.
- scripts/push_worklog_to_owui.sh — загружает WORK_LOG.md в базу через API.
- Cron: */5 * * * * push_worklog_to_owui.sh (каждые 5 минут).
- WORK_LOG в базе: 987a25b1, total 23.

Статус:
- WORK_LOG: ✅ в базе (cron */5, не пропадает)
- oikb watch: ✅ только статичные файлы (конфиги, скрипты)

2026-12-19 — T-INVEST: РАЗДЕЛЕНИЕ CRON ПО ТФ (RESOURCE_EXHAUSTED)
Контекст: 291 тикер × 4 ТФ = 1164 запроса/мин — превышение лимита 600/мин → RESOURCE_EXHAUSTED.

Что сделано:
- tinvest_candles_collector.py: добавлен аргумент --tf (фильтр по ТФ).
- Cron разделён: M10 — */10, H1 — 0 7-20, H4 — 0 7-20/4, D1 — 0 18.
- Проверено: M10 (291 запрос/мин) — без RESOURCE_EXHAUSTED.

Статус:
- RESOURCE_EXHAUSTED: ✅ обход (разделение по ТФ)

2026-12-20 — ДАННЫЕ ПЕРЕНЕСЕНЫ В ОТДЕЛЬНЫЙ РЕПОЗИТОРИЙ finlab-data (PRIVATE)
Контекст: данные (parquet) засоряли основной репозиторий supercandles-data.

Что сделано:
- Создан приватный репозиторий finlab-data (GitHub).
- Данные перенесены: candles, supercandles, futoi_1h, funding, tradestats, hi2, mega_alerts, sector_indices.
- Основной репозиторий: data/ убран из git (git rm --cached), добавлен в .gitignore.
- push_candles_data.sh → пушит в finlab-data (candles).
- push_supercandles_data.sh → пушит в finlab-data (supercandles).
- Cron: push_candles (5 * * * *), push_supercandles (35 * * * *).

Статус:
- Данные: ✅ в finlab-data (private)
- Основной репо: ✅ чистый (только код/документация)
- Push-скрипты: ✅ работают

2026-12-20 — T-INVEST: INTERNAL 70001/70002 (ошибки T-Invest, не наши)
Контекст: VK-бот спамил ошибками 70001/70002 по M10 (UPRO, HHRU, KMEZ, INGR, CF, HK, HS, IV, LE, MY, RZSB, LNZL, MISB, KRSB, 92, CA, FE, IN, KR, KZ, MRSB, KLSB, JNOS, ZILL, DL, HX, OJ, APTK, GAZAP, TORS, NNSBP, BD, FN, HO, IB, OG, SPBE, MSNG, VGSBP, CHKZ, URKZ, BT, FF, IP, MA, MC, BSPB, MRKZ, AN, AS, BN, BZ, CC, CS, DJ, DX, NKHP, PRFN, EVR, SAGOP, CM, EH, GU, MG, MV, N2, T, AKRN, NV).

Причина: INTERNAL 70001/70002 — внутренние ошибки сервера T-Invest (не наши). Рекомендация T-Invest: повторить запрос позже.

Что сделано:
- 70001 добавлен в IGNORE_PATTERNS check_collector_logs.py (VK-бот не спамит).
- 70002 уже был в IGNORE_PATTERNS.

Статус:
- 70001/70002: ✅ игнорируются (VK-бот не спамит)
- RESOURCE_EXHAUSTED: ✅ обход (разделение cron по ТФ)

2026-12-21 — AS: ИСКЛЮЧЁН ИЗ T-INVEST (нет в T-Invest), contract_cache WT Z6→F7
Контекст: VK-бот писал «AS: свечи не обновлялись 4 дней». AS — в DEAD_TICKERS, но check_data_freshness не исключает DEAD. AS — фьючерс, в T-Invest нет (70001).

Что сделано:
- tinvest_candles_collector.py: AS добавлен в skip (как TR).
- contract_cache.json: обновлён (WT: WTZ6 → WTF7).

Статус:
- AS: ✅ skip в T-Invest (не ERROR)
- contract_cache: ✅ обновлён

2026-12-21 — check_data_freshness: SKIP DEAD_TICKERS (VK-бот не спамит AS)
Контекст: VK-бот писал «AS: свечи не обновлялись 4 дней». AS — в DEAD_TICKERS, но check_data_freshness не исключал DEAD.

Что сделано:
- check_data_freshness.py: импорт DEAD_TICKERS, continue для мёртвых тикеров (строка 89).
- AS (и другие DEAD_TICKERS) больше не попадают в freshness-отчёт.

Статус:
- VK-бот: ✅ не спамит AS (и другие DEAD_TICKERS)

2026-12-21 — УСТАНОВЛЕНЫ СЕРТИФИКАТЫ НУЦ МИНЦИФРЫ (Мосбиржа)
Контекст: Мосбиржа переходит на сертификаты НУЦ Минцифры. Без установки — ошибки проверки сертификата при API-запросах.

Что сделано:
- Скачаны russian_trusted_root_ca_pem.crt и russian_trusted_sub_ca_pem.crt с gu-st.ru.
- Установлены в /usr/local/share/ca-certificates/russian-trusted/, update-ca-certificates.
- Сертификат добавлен в certifi (venv) для Python-запросов.
- Проверено: trust list | grep Russian — OK.

Статус:
- Сертификаты Минцифры: ✅ установлены (система + Python)

2026-12-21 — СЕРТИФИКАТЫ НУЦ МИНЦИФРЫ: ПРОВЕРЕНО (работает)
Контекст: Мосбиржа переходит на сертификаты НУЦ Минцифры.

Что проверено:
- trust list | grep "Russian Trusted" — OK (Russian Trusted Root CA).
- curl → 200 (системный).
- Python requests → 200 (через системные CA).
- p11-kit установлен (trust list работает).

Статус:
- Сертификаты Минцифры: ✅ работают (система + Python)

2026-12-21 — AI-ОТЧЁТЫ ЗАГРУЖЕНЫ В БАЗУ ЗНАНИЙ OWUI (20 файлов)
Контекст: Gemini_FinLab не видела свежие отчёты (только статичные файлы в kb/). Отчёты лежат в logs/ai_daily/ и logs/ai_weekly/.

Что сделано:
- Загружены все отчёты через API (POST /api/v1/files/ с knowledge_id): 17 daily (20261203–20261221) + 3 weekly (W49/W50/W51).
- Создан скрипт push_ai_reports_to_owui.sh (cron */30 — последний daily + weekly).
- В базе: 46 файлов (включая 20 отчётов).

Статус:
- AI-отчёты: ✅ в базе знаний (20 файлов)
- Автозагрузка: ✅ cron */30 (push_ai_reports_to_owui.sh)

2026-12-21 — AI-ОТЧЁТЫ: АВТОЗАГРУЗКА В OWUI КАЖДЫЕ 5 МИН + 19:35
Контекст: cron */30 загружал отчёты раз в 30 мин (daily 19:30 → 20:00, долго). Нужно 19:35.

Что сделано:
- push_ai_reports_to_owui.sh: cron */30 → */5 (каждые 5 мин).
- Добавлен отдельный cron: 35 19 * * 1-6 (сразу после daily-отчёта в 19:30).
- Daily-отчёт загрузится в 19:35 (через 5 мин после генерации).

Статус:
- AI-отчёты: ✅ в базе (20 файлов)
- Автозагрузка: ✅ */5 + 35 19 * * 1-6 (daily в 19:35)

2026-12-22 — МОДЕЛИ OWUI: ПЕРЕКЛЮЧЕНЫ НА LEGACY (Full Context)
Контекст: Gemini/DeepSeek не читали отчёты (Native mode — модель должна сама вызвать инструмент). Переключили на Legacy.

Что сделано:
- Claude_FinLab, Gemini_FinLab, DS_FinLab → function_calling: legacy (через БД).
- Open WebUI перезапущен.
- Теперь знание (FinLab Project) инжектится в контекст автоматически (Preload files = On).
- Отчёты в базе: 20 файлов (2026-W49/50/51 + 20261203–20261221).

Статус:
- Модели: ✅ Legacy (Full Context)
- Отчёты: ✅ в базе (20 файлов)
- Чтение отчётов: ✅ автоматически (без вызова инструментов)

2026-12-22 — МОДЕЛИ OWUI: LEGACY + PRELOAD_FILES (Full Context)
Контекст: DS_FinLab не видела отчёты (preload_files: None в Legacy → инжекта нет).

Что сделано:
- Claude_FinLab, Gemini_FinLab, DS_FinLab → preload_files: True, function_calling: legacy (через БД).
- Open WebUI перезапущен.
- Теперь знание (FinLab Project, 46 файлов + 20 отчётов) инжектится в контекст автоматически.

Статус:
- Модели: ✅ Legacy + Preload files (Full Context)
- Отчёты: ✅ в базе (20 файлов)
- Чтение отчётов: ✅ автоматически (без вызова инструментов)

2026-12-22 — МОДЕЛИ OWUI: NATIVE + PRELOAD_FILES=FALSE (чтение отчётов через tools)
Контекст: Legacy + Preload files не инжектил все отчёты (только 1 источник). Native + query_knowledge_files — надёжнее.

Что сделано:
- Claude_FinLab, Gemini_FinLab, DS_FinLab → function_calling: native, preload_files: False (через БД).
- Open WebUI перезапущен.
- Модели должны вызывать query_knowledge_files для чтения отчётов (Native mode).

Статус:
- Модели: ✅ Native (чтение отчётов через tools)
- Отчёты: ✅ в базе (20 файлов)

2026-12-22 — pairs_robot_v3: _corr_val init (None → 0.0)
Контекст: _corr_val присваивалась только внутри if _signal is not None, при skip_signal — не определена (или старая).

Что сделано:
- _corr_val = result.get('corr', 0.0) or 0.0 + проверка None (строка 1271).
- py_compile OK, v3 перезапущен (active).
- Коммит cbd0ede, push прошёл.

Статус:
- _corr_val: ✅ инициализирована (None → 0.0)

2026-12-22 — OWUI RAG: TOP_K=20, CHUNK=2000, HYBRID SEARCH
Контекст: модели не находили отчёты (Top K 10, chunk 1024, hybrid off).

Что сделано:
- rag.top_k = 20, rag.top_k_reranker = 20.
- rag.chunk_size = 2000, rag.chunk_overlap = 200.
- rag.enable_hybrid_search = true.
- Open WebUI перезапущен.

Статус:
- RAG: ✅ Top K 20, chunk 2000, hybrid search
2026-12-22 — МИГРАЦИЯ НА BEGET ОТМЕНЕНА. ОСТАЁМСЯ НА FIRSTVDS

Контекст: план миграции на Beget VPS-8 (запись от 2026-12-16, дедлайн ~07.01.2027) — отменён. Решение пользователя.

Решение: остаёмся на FirstVDS (91.132.188.99).

Статус:

Beget VPS-8: ❌ отмена (решение пользователя)
FirstVDS: ✅ остаёмся (8 ГБ RAM, 2 ядра, 40 ГБ NVMe)
План миграции от 16.12: закрыт
2026-12-22 — ФИКСЫ reason (v2) И corr (v3) по AI-отчёту 22.12

Контекст: Daily Report 22.12 выявил два дефекта диагностики.

Проблема 1 (v2, pairs_robot_v2.py, ~строка 1342): skip-записи для BANE-BN_M10
писали reason=z_below_entry при |z|=2.60 ≥ entry_z=1.8. Реальная причина —
несовпавший знак spread_trend (для coint-пар corr-фильтр обходится по дизайну:
use_coint=true в pairs_config_v2.json, residuals уже коинтегрированы).

Фикс: else-ветка разделяет reason — abs(z) >= entry_z → 'spread_trend',
иначе 'z_below_entry'. Бэкап: pairs_robot_v2.py.bak_20261222.

Проблема 2 (v3, pairs_robot_v3.py, строки 568/619 + 1271): corr=0.0 по всем
H4-парам (GD-SV, PD-SV, PT-SV, LK-IMOEXF). Причина: len(merge) = 34–37 < 50
(H4-история копится с начала декабря), rolling(50).corr = NaN → дефолт 0.0
в БД. Дополнительно строка 1271 (`_corr_val = result.get('corr', 0.0) or 0.0`)
затирала None обратно в 0.0.

Фикс: (а) calculate_zscore возвращает corr=None вместо 0.0 (2 места);
(б) точка входа сохраняет None, print показывает 'corr=None (история <50)'.
Бэкапы: pairs_robot_v3.py.bak_20261222, pairs_robot_v3.py.bak_20261222_1271.
Окно corr=50 НЕ снижается — согласовано с обучением ML (ml_pairs_lr.py).

Проверка: py_compile OK; finlab-pairs-v2/v3 перезапущены 23:48/23:52;
БД v3 после 23:52 пишет corr=NULL (подтверждено).
Верификация v2 (reason=spread_trend) — с 07:00 МСК 23.12 на первом M10-цикле.

Не баг (норма): PD-SV_H4 с reason=time в 04:00 (вне окна 07:00–23:00) —
дизайн; ~11–12 мёртвых тикеров в freshness — неликвид/истёкшие.

2026-12-22 — CRON: убран дублирующий вызов push_ai_reports_to_owui.sh (*/5)

Проблема: push_ai_reports_to_owui.sh вызывался из crontab дважды — */5 (каждые
5 минут, строка 111) и 35 19 * * 1-6 (строка 112). При */5 один и тот же
последний daily/weekly отчёт постится в OWUI до 288 раз в сутки — дубликаты
в базе знаний. По правилу 11 отчёты пушатся раз в день после генерации;
*/5 — только для WORK_LOG (push_worklog_to_owui.sh, строка 103 — не задета).

Фикс: удалена строка */5 для push_ai_reports_to_owui.sh
(crontab -l | sed '/.../d' | crontab -). Проверка: crontab -l | grep -c
"push_ai_reports_to_owui" = 1 (только вечерний вызов 35 19 * * 1-6).

Также: скрипт scripts/push_ai_reports_to_owui.sh закоммичен (13d3c43),
API-ключ переведён на env-фолбэк ${OWUI_API_KEY:-...}.

Коммиты сессии: 13a768d (fix v2 reason + v3 corr), bc0f6fa (contract_cache),
13d3c43 (push_ai_reports_to_owui.sh).

2026-12-23 00:35 — ИНЦИДЕНТ: crontab стёрт и восстановлен

Проблема: при комментировании owui-строк sed-команда с незакрытой скобкой
вернула пустой stdout, и `crontab -` установил ПУСТОЙ crontab (~40 заданий
перестали выполняться). Потерянный интервал: 00:25–00:30 МСК 23.12 (ночные
задания — futoi_1h в 00:05 и др. — потеряли один запуск, данные нагонятся
следующим слотом; роботы v1–v3 под systemd не пострадали).

Восстановление: собран /tmp/cron_final.txt из снапшота kb/crontab.txt
(19.12 19:58) + .bash_history (tinvest per-tf, ai_daily 30 19 * * 1-6)
+ сверка фактических запусков с journald. Установлен: 108 строк,
41 активное задание. Owui-строки закомментированы (OWUI отключён 23.12):
oikb sync, push_worklog_to_owui, push_ai_reports_to_owui.

Мера от повторения: crontab -l сохраняется в kb/crontab.txt при каждом
изменении (сделано при восстановлении); снапшот коммитится в git —
восстановление одной командой: crontab /root/finlab/kb/crontab.txt.
Урок: правки crontab — только через временный файл с проверкой wc -l
ДО установки, никогда через трубу с sed | crontab -.

2026-12-24 — AI-ОТЧЁТ 23.12 НЕ СОЗДАН: ПОДПИСКА VSEGPT ЗАКОНЧИЛАСЬ
Контекст: ai_daily_cron.log 23.12 19:30 — VseGPT HTTP 400: "Your subscription end, your account are freezed until renew".

Что выяснено:
- Подписка VseGPT закончилась → аккаунт заморожен → ai_daily_report.py не смог сгенерировать отчёт.
- Файл 20261223.md не создан (последний — 20261222.md).
- Cron (30 19 * * 1-6) и email-переменные (.env) — на месте.

Решение:
- Продлить подписку VseGPT (личный кабинет).
- После продления — сгенерировать отчёт за 23.12 вручную.

Статус:
- Причина: ✅ подписка VseGPT закончилась
- Cron/email: ✅ на месте
- Отчёт 23.12: ⏳ после продления подписки

2026-12-24 — AI-ОТЧЁТ 24.12: VSEGPT РАБОТАЕТ, EMAIL ОТПРАВЛЕН
Контекст: 23.12 — подписка VseGPT закончилась (HTTP 400), отчёт не создан. 24.12 — VseGPT работает (200).

Что выяснено:
- VseGPT работает (200), подписка продлена (или ошибка была временной).
- Отчёт 24.12 создан (20261224.md), email отправлен (archakoffden@yandex.ru).
- OpenWebUI note: HTTP 401 — не критичен (OWUI не используем, cron закомментирован).
- Отчёт 23.12 не создан (VseGPT был заморожен).

Статус:
- VseGPT: ✅ работает
- AI-отчёт 24.12: ✅ создан, email отправлен
- OWUI: ⏸️ не используем (cron закомментирован)

2026-12-24 — ПРОВЕРКА ДАННЫХ ALGOPACK В finlab-data (для тестирования)
Контекст: проверка, подходят ли Algopack-данные в finlab-data для тестирования роботов.

Что проверено:
- SuperCandles: свежие (2026-12-24 10:55), 4337 строк GAZP.
- FutOI 1H: свежие (2026-12-24 11:00), 21433 строк.
- HI2: hi2_daily.parquet — 23.12 18:05 (обновляется в 18:00, сегодня ещё не было), 8235 строк, 219 тикеров.
- MegaAlerts: 8988 алертов (сегодня), BY — 0 алертов (норма).
- MRSB_hi2.parquet / BY_alerts.parquet — старые (15.12), но это не баг (нет данных по этим тикерам).

Вывод:
- Algopack-данные в finlab-data — свежие, подходят для тестирования/фильтров/ML.
- Свечи T-Invest (data/candles/) — основной источник для pairs_robot (z-score/corr).
- Algopack — дополнительный (SuperCandles — фильтры, FutOI/HI2/MegaAlerts — гипотезы).

2026-12-24 — ВЕРИФИКАЦИЯ v2: ФИКС spread_trend РАБОТАЕТ
Контекст: проверка, что фикс reason (spread_trend vs z_below_entry) в pairs_robot_v2.py применился.

Что проверено:
- journalctl -u finlab-pairs-v2: 284 строки с spread_trend (с 22.12 20:00).
- БД pairs_robot_v2.db (BANE-BN_M10, с 23.12 07:00): spread_trend|1, z_below_entry|124.
- Фикс работает: при |z| >= entry_z и несовпавшем spread_trend — reason=spread_trend.

Статус:
- Фикс v2 (spread_trend): ✅ подтверждён (1 запись в БД)

2026-12-24 — КАРАНТИН SFIN-SH_M10: ПОДТВЕРЖДЁН (enabled=false, в signals нет)
Контекст: проверка синхронности карантина SFIN-SH_M10 (конфиг vs БД).

Что проверено:
- pairs_config_v2.json: SFIN-SH_M10 enabled: False (строка 2767: "SFIN-SH_M10 disabled: карантин corr<0.5").
- signals (БД v2): 8 пар (BANE-BN, BELU-NB, EURRUBF-USDRUBF, GD-PT, GD-SV, LK-IMOEXF, PD-SV, PT-SV) — SFIN-SH нет.
- Карантин — в конфиге (не в БД). Таблицы quarantine нет — норма.
- journalctl: "ML: SFIN-SH_M10 (auc=0.618)" — ML-модель загружена, не сигнал.

Статус:
- SFIN-SH_M10: ✅ disabled (карантин, в signals нет)
- Карантин: ✅ в конфиге (синхронно)

2026-12-25 — v3 corr=NaN: НЕ БАГ (H4-история < 50, копится)
Контекст: Daily Report 25.12 — v3 corr=NaN на H4-проверках 02:28–14:19.

Что проверено:
- БД v3 (с 23.12): corr есть (LK-IMOEXF -0.235, PT-SV 0.483, PD-SV 0.764, GD-SV 0.893 — 18:19).
- corr=NULL: 16 строк (corr=NaN, H4-история < 50).
- Фикс 22.12 работает: corr=None → NULL (строка 1271-1273).
- H4-история копится с начала декабря — окно 50 наберётся к концу декабря.

Статус:
- v3 corr: ✅ работает (NULL — пока мало H4-истории, не баг)
- Фикс 22.12 (corr=None → NULL): ✅ подтверждён

2026-12-25 — v1: ОКНО ТОРГОВЛИ 18:00 → 23:00 (как v2)
Контекст: v1 торговал до 18:00, v2 — до 23:00. Решение: расширить окно v1 до 23:00.

Что сделано:
- pairs_robot.py (строка 1228): _is_trading_time = (7 <= _hour < 23) (было < 18).
- py_compile OK, finlab-pairs перезапущен.

Статус:
- v1 окно: ✅ 07:00–23:00 (как v2)

2026-12-25 — АВТОКОММИТ/АВТОПУШ (cron */15)
Контекст: ручные коммиты — долго. Автоматизируем.

Что сделано:
- scripts/auto_commit_push.sh (git add -A → commit → push origin master).
- Cron: */15 * * * * (каждые 15 минут).
- Лог: logs/auto_commit_push.log.
- README: раздел 9 (автокоммит/автопуш).

Статус:
- Автокоммит/автопуш: ✅ cron */15

2026-12-25 — AI-АНАЛИЗ ALGOPACK (IMOEXF, CNYRUBF): СКРИПТ + CRON */4
Контекст: нужен свободный AI-анализ Algopack по IMOEXF и CNYRUBF (не SBER/GAZP).

Что сделано:
- scripts/ai_algopack_analysis.py — свободный промпт (сигнал LONG/SHORT/нет, сила, уверенность, одна гипотеза).
- Данные: FutOI, HI2, MegaAlerts, TradeStats, SuperCandles (только акции), RVI.
- Cron: 0 */4 * * * (каждые 4 часа).
- Лог: logs/ai_algopack_cron.log, ответы: logs/ai_algopack/.
- Промпт: пояснение (SuperCandles — только акции, TradeStats — tail(3), не «обрезаны»).
- README: раздел 10.

Статус:
- AI-анализ Algopack (IMOEXF, CNYRUBF): ✅ скрипт + cron */4

2026-12-25 — ПЛАН НА 26.12: BYBIT-РОБОТ (п. 13 IDEAS)
Контекст: IDEAS п. 13 (крипта на Bybit) — pending. Решение: начать 26.12.

Что есть по Bybit (WORK_LOG 06.12):
- API-ключи (Read-Only) в .env (BYBIT_API_KEY, BYBIT_API_SECRET).
- bybit_collector.py — H4 (BTC/ETH/SOL, 10 000 строк, свежие). M10 — пусто (Bybit не поддерживает).
- Funding: funding_BTCUSDT.parquet, funding_ETHUSDT.parquet, funding_SOLUSDT.parquet.
- OI — НЕТ (нужен сборщик, п. 34 IDEAS).

План на 26.12:
1. Сборщик OI (bybit_oi_collector.py) — /v5/market/open-interest (BTC/ETH/SOL, H1) → data/bybit/oi_{symbol}.parquet.
2. Робот funding_paper.py / funding_sim.py (BTC) — systemd-юниты (упомянуты 05.12, не созданы).
3. Walk-forward на крипто-парах (BTC/ETH, BTC/SOL) — коинтеграция, спред, entry_z.

Статус:
- Bybit-робот: ⏳ 26.12 (начать с OI-сборщика)

2026-12-27 — AI-АНАЛИЗ ALGOPACK (IMOEXF, CNYRUBF): EMAIL РАБОТАЕТ
Контекст: ai_algopack_analysis.py — добавлен email (send_email, как в ai_daily_report.py).

Что сделано:
- ai_algopack_analysis.py: send_email (smtplib, YANDEX_EMAIL, YANDEX_APP_PASSWORD, REPORT_EMAIL_TO).
- Проверено: email пришёл (IMOEXF, CNYRUBF — анализ).
- Cron: 0 */4 * * * (каждые 4 часа).

Статус:
- AI-анализ Algopack: ✅ email работает (4 раза в день)

2026-12-27 — index_v1: ДСВД (воскресенье) + D1 end <= now
Контекст: index_v1 закрыл GAZP LONG в воскресенье 19:19 (вне окна ДСВД). Причина: is_moex_trading_day не учитывал ДСВД, load_d1 не проверял end <= now.

Что сделано:
- is_moex_trading_day: убрано "Вс = выходной" (ДСВД в воскресенье, кроме NO_TRADE_WEEKENDS).
- in_trading_window: выходные — 07:00–19:00 (ДСВД), будни — 07:00–23:00.
- load_d1: проверка end <= now (D1 закрыта; T-Invest D1 — 03:00 МСК следующего дня).
- py_compile OK, finlab-index-robot-v1 перезапущен.

Статус:
- index_v1: ✅ ДСВД + D1 end <= now

2026-12-27 — ДОКАЗАТЕЛЬСТВО: 27.12.2026 ТОРГИ НА МОСБИРЖЕ БЫЛИ (ДСВД)
Контекст: index_v1 закрыл GAZP LONG в воскресенье 27.12 — вопрос, как?

Доказательство (официальный регламент Мосбиржи):
- Торги проводятся во все выходные, КРОМЕ: 3–4/10–11.01, 14–15.02, 7–8/21–22.03, 9–10.05, 20–21.06, 1–2/15–16.08, 12–13.09, 24–25.10, 5–6.12.
- 27.12.2026 — НЕ в списке исключений → торги были (ДСВД 09:50–19:00 МСК).
- ДСВД — часть следующего торгового дня (понедельника).
- Подтверждение: Т-Банк Пульс (12.12.2026) — "26–27 декабря (сб–вс) — последние полноценные выходные".

Статус:
- 27.12.2026: ✅ торги были (ДСВД)
- index_v1 закрытие GAZP LONG: ✅ корректно (не баг)

2026-12-27 — futoi_collect: РАЗОВЫЙ СЕТЕВОЙ СБОЙ (iss.moex.com, RemoteDisconnected)
Контекст: VK-бот 27.12 17:30 — ConnectionError/MaxRetryError в futoi_collect_cron.log.

Что выяснено:
- iss.moex.com:443 — RemoteDisconnected (Мосбиржа закрыла соединение, таймаут/перегрузка).
- Не баг кода — сетевой сбой на стороне Мосбиржи.
- Следующий запуск (18:30) — успешно (179406 новых записей).
- VK-бот "восстановлены" — следующий запуск ок.

Статус:
- futoi_collect: ✅ разовый сбой (не баг)

2026-12-27 — AI-АНАЛИЗ ALGOPACK: МЕТОДОЛОГИЯ ORDER FLOW (OI + CVD + ABSORPTION)
Контекст: свободный промпт давал "поток сознания". Добавлена методология Order Flow.

Что сделано:
- ai_algopack_analysis.py: промпт обновлён — OI (4 квадранта), CVD (absorption), подтверждение (OI+CVD+цена), вывод (LONG/SHORT/нет, сила, уверенность, горизонт).
- Проверено: вывод структурирован (IMOEXF — нет сигнала, CNYRUBF — смешанный: fiz short covering + yur new shorts, buy absorption).

Статус:
- AI-анализ Algopack: ✅ методология Order Flow (OI + CVD + absorption)

2026-12-27 — AI-АНАЛИЗ ALGOPACK: max_tokens 1500 → 3000 (ПОЛНЫЙ ФАЙЛ)
Контекст: файл 20261227_2022.md был обрезан (CNYRUBF вывод отсутствовал) — max_tokens=1500 мало.

Что сделано:
- ai_algopack_analysis.py: max_tokens 1500 → 3000.
- Проверено: файл 20261227_2022.md — полный (IMOEXF + CNYRUBF + сводка), email — полный.
- fname.write_text возвращён (файл сохраняется).

Статус:
- AI-анализ Algopack: ✅ полный файл + email (max_tokens 3000)

2026-12-27 — AI-АНАЛИЗ ALGOPACK: CRON 0 20 * * * (1 РАЗ В ДЕНЬ, 20:00)
Контекст: было 0 */4 * * * (4 раза в день). Решение: 1 раз в день, 20:00.

Что сделано:
- crontab: ai_algopack_analysis.py — 0 20 * * * (20:00, раз в день).
- (исправлен сломанный crontab после sed).

Статус:
- AI-анализ Algopack: ✅ 1 раз в день (20:00)

2026-12-27 20:36 — ЧИСТКА: снапшот crontab + untrack logs/ai_algopack

Проверено:
- crontab: 113 строк / 44 задания, ai_algopack — одна строка (0 20) — дублей нет.
- Снапшот kb/crontab.txt обновлён, сходится (OK).
- logs/ai_algopack/ (14 отчётов *.md) выгружены из индекса (70d8f5b2); .gitignore запрещает logs/ — авто-коммит (git add -A без -f) их не вернёт.
- auto_commit_push.sh: git add -A, push origin master — без -f, безопасно.
- .env, *.db, *.parquet — вне индекса (проверено git ls-files), утечек нет.

Статус: ✅ все три находки разрулены; проверка возврата — после автокоммита 20:45.

2026-12-28 17:40 — BYBIT: ДАННЫЕ ВОССТАНОВЛЕНЫ, CRON УСТАНОВЛЕН

Контекст: все 10 файлов data/bybit/ устарели (16.11–06.12). Причина: сборщики не были в cron.

Что сделано:
- bybit_collector.py (H4): ручной запуск — BTC/ETH/SOL H4 до 12:00 28.12 (10000 строк).
- bybit_h1_collector.py: ручной запуск — BTCUSDT H1 17520 строк (2 года), до 14:00 28.12.
- bybit_funding_collector.py: ручной запуск — funding BTC/ETH/SOL до 08:00 UTC 28.12.
- bybit_oi_collector.py — СОЗДАН (IDEAS п.34): /v5/market/open-interest, BTC/ETH/SOL, H1, append + дедуп по ts. Схема старых файлов (ts, openInterest) сохранена. Первый запуск: +1000 строк/символ, всего 41000, last 14:00 28.12 — разрыв 16.11→28.12 закрыт.
- Cron (правило 16, wc -l ДО установки): 10/15/20 * * * * (H1, funding, OI) + 25 */4 * * * (H4). Итого 117 строк, снапшот kb/crontab.txt обновлён.
- Нюанс: bybit_h1_collector тянет полную историю каждый час (17 чанков) — на потом инкремент. PAGES=5 покрывает разрыв до ~1000 ч; при простое >6 недель поднять PAGES.

Статус:
- Bybit-данные (свечи H1/H4, funding, OI): ✅ все свежие, cron 4 задания.
- Следующий шаг: walk-forward BTC/ETH и BTC/SOL (коинтеграция, спред, entry_z).

2026-12-28 18:00 — CRYPTO: КАРТА СТАЦИОНАРНОСТИ — РЕЖИМЫ ЕСТЬ

Метод: rolling-ADF (окно 2000 ч, шаг 720 ч), OLS-beta на log-ценах, 22 окна на пару.

Результат:
- BTC/ETH: p<0.05 в 32% окон; кластеры 2025-09..2026-04 и 2026-06..2026-11.
- BTC/SOL: p<0.05 в 32%; кластеры 2024-12..2025-04, 2025-09..2026-03, 2026-07..2026-11.
- ETH/SOL: p<0.05 в 23%; кластеры 2025-05..2026-03, 2026-07..2026-12.
- Стационарность кластеризуется (два общих режима) — режим-фильтр обоснован.
- Сейчас (окно 09..12.2026): BTC/ETH 0.667, BTC/SOL 0.672 — НЕ стационарны; ETH/SOL 0.065 — стационарна.

Решение: walk-forward на ETH/SOL с режим-фильтром (rolling-ADF 720 ч, вход p<0.1).
BTC-пары — в наблюдении. В walk-forward добавить funding (8-часовые ставки) в PnL.
- Финал: fold-Sharpe ETH/SOL ez1.8 = +1.21 (worst -0.045); ez2.2 = +2.03, но концентрация в фолде 6. Кандидат: ez1.8.

2026-12-28 21:15 — AI ALGOPACK: ФОРМАТ ОТЧЁТА v2

Патч ai_algopack_analysis.py:
- Промпт: убраны пункты 1–3 (кухня), навязан формат "топ-карточка (если сильный сигнал) + лаконичные строки прочих".
- Уровни цены и время — только из данных: добавлен блок "ЦЕНЫ {тикер}" (tail(6) tradestats, цена+время).
- TradeStats расширен tail(3) -> tail(6) (окно ~1ч для ТФ 10м).
- Бэкап: ai_algopack_analysis.py.bak_20261228.

Тест 21:15: формат соблюдён. Карточки не было (сильного сигнала нет — правило сработало).
Уровни честные (12.266-12.274 / 2166.0-2173.0), время из данных. CNYRUBF понизил сигнал сильный->средний по свежим барам.

2026-12-29 18:45 — BYBIT: ИНЦИДЕНТ СБОРА H4

Симптомы: 12:25 ETH — rate limit (гонка 4 сборщиков за лимитом IP);
16:25 cron запустился, BTC/SOL записаны, процесс с ETH убит без следа (OOM в kernel не найден).
Патчи: ретраи 5/15/30с + пауза 0.3с в bybit_collector.py; M10 удалён (всегда пуст — минус 3 запроса/прогон);
flush=True (форензика при будущем убийстве); cron H4 :25 -> :45 (отступ от OI :20);
logrotate 4 bybit-логов (copytruncate, 7 дней) — бот перестанет читать вечные ERROR.
Под наблюдением: с 12:25 незакрытый H4-бар пропадает из ответов (кэш Bybit?) — проверка на 20:45.

2026-12-29 19:15 — CRYPTO ROBOT: УПРАВЛЕНИЕ + ОПИСАНИЯ

crypto_paper_signals.py: управление как у парных роботов — control_ETHSOL.json
(enabled/paused/command), команда применяется скриптом и стирается; PAUSE ведёт
позицию без новых входов, STOP закрывает позицию с reason=stop и ставит SKIPPED.
Дашборд: в карточке ETH/SOL кнопки Старт/Пауза/Стоп (прогон скрипта из кнопки),
заглушка BTC-роботов заменена описаниями для каждого из трёх селекторов.
Смоук-тест PAUSE/START из CLI — чисто. Текущий срез: z=+2.15, ADF p=0.31, режим OFF.

2026-12-29 19:30 — OVERVIEW: ETH/SOL В ОБЗОРНОЙ ВКЛАДКЕ

Слот крипто-робота в _robots_stats (control/position/trades из data/crypto_signals).
Обзор: WR и открытые позиции учитывают крипто-сделки, «Активных роботов» +1 при enabled,
карточка в списке роботов с PnL в z-пунктах и индикатором 🟢/🔴. Рублёвый PnL и график
по дням крипто-робота не подмешивают (paper-PnL в z).
Инцидент: KeyError 'db' — три цикла обзора ждали SQLite-ключ; guard is_crypto во все три.
Уроки: якоря в replace — полной строкой с отступами; ast.parse до write_text; при добавлении
слота в общий словарь грепать всех потребителей ('db') до коммита, а не после traceback.

2026-12-29 19:35 — CRYPTO: VK-УВЕДОМЛЕНИЯ

send_vk() в crypto_paper_signals.py: токен и peer из env с фолбэком на /root/finlab/.env,
канал — группа (VK_GROUP_ID), как у pairs_quarantine. Ошибки VK не роняют робота.
OPEN: side, z, beta, adf_p. CLOSE: причина (z_exit/time_stop/stop с ⚠️), PnL в z, часы.
Все тексты с пометкой paper. Тестовая отправка доставлена в группу.

2026-12-29 19:40 — ПЛАН НА 30.12 (TODO, в порядке приоритета)

1. [v2] EURRUBF-USDRUBF_H4: corr=-0.18 стабильно < 0.5, пара фактически не торгует.
   Действие: disable пары (аналог SFIN-SH_M10) или пересчёт beta — после walk-forward.
2. [v3] corr=null во всех signals: Кальман не пишет corr, corr_gate не контролируется.
   Действие: добавить запись corr в signals при генерации. ПРИОРИТЕТ: после EURRUBF,
   т.к. при развале пары z считается от мёртвого beta без страховки.
3. [v2] Мониторинг corr по H4-парам GD-PT (-0.208), PT-SV (0.271), PD-SV (0.215):
   при |z|→entry_z возможен массовый corr_gate. Ничего не патчить, только наблюдать;
   решение — после WF и накопления статистики.
4. [отчёт] ai_daily_report.py: секция крипто-робота — парсить STATUS-строки за 24ч из
   logs/crypto_signals.log (прогоны, режим ON/OFF, позиция, z). Сейчас в отчёте робота нет.
5. [index_v1] Гипотезы по divergence SBER/GAZP vs MOEXFN (бэклог, НЕ внедрять без WF):
   окно z 20/60 дней; двухуровневая зона (>2 сигнал, 1.5-2 наблюдение);
   равновзвешенный эталон сектора вместо одного MOEXFN.
6. Утро: tail -15 logs/crypto_signals.log — сверить ночные прогоны (ожидается 10-12
   STATUS-строк), первый cron с VK прошёл в 21:40 29.12, H4-коллектор — 20:45.

Контекст дня: 11fd66f1 — обзор+guard is_crypto; VK-уведомления проверены тестом (доставлено).
Пассивная фаза до утра: ничего не трогать.

## 2026-12-29, вечер (21:05)

### Итог дня
- 20:00 Algopack Analysis: CNYRUBF LONG (сильная: vol/OI 99.9-pctl, подтверждение >12.320, ослабление <12.312, риск — 81% физиков в лонге) / IMOEXF SHORT (слабая: OI на минимумах, sell absorption, подтверждение <2179.0).
- Визуализация сигнала: макет карточки (уровни / триггеры факт-против-порога / потоки 4ч / риск-рамка) собран и проверен по верстке. Формат одобрен пользователем.
- Разведка по «памяти» отчётов: перцентильная логика — в экосистеме mega_alerts (FinLabPy/My_Indicators/mega_alerts.py, get_mega_alerts(days=2)); окно порогов НЕ найдено — продолжить поиск завтра. Архив отчётов есть: logs/ai_algopack/*.md с 2026-12-25 (5 дней).
- Решение по архитектуре: SQLite (data/algopack.db) со СТРУКТУРИРОВАННЫМИ сигналами, не текстами отчётов. Схема signals: report_date/instrument/direction/strength/trigger_time/trigger_types/confirm_level/weaken_level/status/outcome_time/outcome_price.
- Инцидент (ложная тревога): STATUS крипто-робота «стоял» на баре 17:00 — это 20:00 МСК, Bybit отдаёт UTC. Данные целы, коллектор штатен, патч H4 (ретраи, отказ от M10) не при чём. Виноват смешанный часовой пояс в системе наблюдения.

### План на 2026-12-30 (по приоритету)
1. Крипто-робот: закрытые бары в STATUS (сдвинуть cron с :10 или отбрасывать незакрытый бар) + унифицировать пояса (метка МСК в STATUS). Проверить логи первого cron с VK (21:40 29.12).
2. SQLite-журнал сигналов: создать data/algopack.db, writer в генераторе отчёта, парсер архива logs/ai_algopack/*.md за 25–29.12 (восстановить историю задним числом).
3. Секция «вчерашние сигналы: исходы» в ai_algopack_analysis.py (confirmed/weakened/expired).
4. EURRUBF-USDRUBF: corr -0.18 — сверить beta, решить пересчёт или disable.
5. corr-проверка в v3 (после EURRUBF).
6. Разведка: где считаются перцентильные пороги (окно истории «аномальности»).
7. Бэклог: H1-коллектор гоняет полную историю (17.5k строк x 3 тикера) каждый час — перевести на докачку хвоста. Вечером: рендер карточки сигнала по cron (после п.3).

### Ритуалы (неизменны)
ast.parse до записи / не патчить без WF / якоря полной строкой / tail -15 утром / в пассивной фазе только читать, не трогать.

- 21:18: diary remote недоступен — GitHub отдаёт 404 на ArchakovBullet/finlab-diary (удалён, переименован или приватен; grep по скриптам и kb рабочих ссылок не нашёл). Push в origin прошёл, WORK_LOG живёт в supercandles-data. Задача на завтра: создать/найти finlab-diary на GitHub и восстановить remote.

- 21:20: diary закрыт окончательно — пользователь подтвердил, что удалил finlab-diary на GitHub сам, как ненужный. Правило паспорта исправлено (push только в origin), ссылка из раздела «Ссылки» зачёркнута. Пункт «восстановить diary» из записи 21:18 снят.

2026-12-30 — BYBIT H1: ИНКРЕМЕНТ + ИСТОРИЯ СОХРАНЕНА (17520 строк)
Контекст: bybit_h1_collector.py тянул 2 года (17 чанков) каждый час → rate limit. Инкремент перезаписал историю (1 строка).

Что сделано:
- bybit_h1_collector.py: инкремент (start = last begin + 1), concat + dedup (df_old + df_new).
- История восстановлена: BTC/ETH/SOL — 17520 строк (2024-12-30 → 2026-12-30).
- print: len(df_out), df_out first/last (не df).
- Cron: 10 * * * * (H1 — 1 чанк, не 17).

Статус:
- Bybit H1: ✅ инкремент + история (17520 строк)
- Rate limit: ✅ обход (1 чанк вместо 17)

## 2026-12-30 — ВЕЧЕР: ЧЕКЕР ЛОГОВ — ЧЕСТНАЯ СЕМАНТИКА (окно по смещению)
Контекст: VK-пары "⚠️ → ✅" каждые 2 ч по bybit_h4.log. Причина: окно "последние 50 строк" — ERROR от 29.12 вечно всплывала/уходила из окна при редких записях в лог.

Что сделано:
- b99d3305: bybit_collector H4-инкремент (start от last begin, фильтр незакрытых баров, 1 запрос вместо 10). Прогон 16:45: "+2 строк, всего 10001, last: 08:00".
- 72a5ba74: чекер — дедуп в main (prev vs curr по active_problems), честные статусы вместо ложных "восстановлено".
- 00992f8c: чекер — окно по смещению файла (_off:<log> в state), читаются только новые строки с прошлого прогона.
- state сброшен (active_problems=0), 173 смещения сохранены; смоук 19:13: "Изменений нет. Активных проблем: 0", VK молчит.
- fa012d2e: crypto_paper_signals — метка МСК в STATUS; data/algopack.db — таблица signals создана.

Уроки:
- Дедуп по окну count-N ненадёжен при редких записях — только окно по смещению/времени.
- KeyError '240' (интервал по имени TF, не коду Bybit) — фикс утром, записан как инцидент.

## 2026-12-30 — ВЕЧЕР 2: РАССЫЛКИ — РАЗДЕЛЕНИЕ И СЛОЙ D1
Контекст: два письма (daily_report 19:30 и AI Algopack 20:00) склеивались почтовым клиентом в одно без разделителей.

Что сделано:
- a7861599: темы [DAILY] / [ALGOPACK]; ai_algopack_analysis — новый слой D1 (agregat tradestats по 3 дням: OHLC, vol, buy_share + futoi_daily fiz/yur), без новых сборщиков — данные уже на диске.
- 404d7496: порядок слоёв в письме D1 -> 4ч -> 10м (от фона к уровням входа); запрет смешивания метрик между слоями в промпте — fiz_buy_ratio больше не всплывает в D1.
- Смоук-прогон перед каждым коммитом (правило дня) — оба патча проверены на живом прогоне, письмо читается.

Уроки:
- Смоук-прогон скрипта обязателен ДО коммита: NameError (datetime) и KeyError '240' родились из проверки только ast.parse.
- Запрет смешивания слоёв сформулирован явно в промпте — модель перестала таскать часовые метрики в дневной блок (проверено на смоук-письме 20:23).
- Если слой данных пуст (нет date_col в parquet) — функция возвращает None, скрипт не падает (защита if-ами).

## 2026-12-30 — ВЕЧЕР 3: КОНТРОЛЬНЫЕ ТОЧКИ — ВСЁ ЧИСТО
- Крон 20:40/21:40/22:40: STATUS с MSK=, без Traceback (фикс 2db85859 подтверждён в кроне).
- signals: 4 записи, последняя бар 19:00 UTC (z=-2.80, regime=OFF).
- Чекер: алерт 20:00 (старый traceback 19:40) -> самовосстановление 20:30 -> тишина 21:00-22:30.
- H4: инкременты идут, SOL отстаёт от BTC/ETH на цикл (источник с задержкой).

Найти на завтра:
1. Дубль бара в signals: бар 15:00 записан 3 раза (смоук 20:05 + кроны 20:40/21:40 — источник с задержкой). Лечение: писать, только если бар новее последнего в БД.
2. Счётчик H4 у SOL: "+2 строк (всего 10002)" при предыдущем 10001 — сверить логику инкремента.
