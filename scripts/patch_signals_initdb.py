#!/usr/bin/env python3
"""Добавить CREATE TABLE IF NOT EXISTS signals в init_db() pairs_robot.py и pairs_robot_v2.py"""
import shutil, datetime, py_compile
from pathlib import Path

signals_sql = """
    # Таблица сигналов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pair_name TEXT NOT NULL,
            base_pair TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            time TEXT NOT NULL,
            z REAL,
            corr REAL,
            beta REAL,
            spread_trend REAL,
            signal_type TEXT,
            status TEXT NOT NULL,
            reason TEXT,
            ml_proba REAL,
            entry_z_rule REAL,
            exit_z_rule REAL,
            price_a REAL,
            price_b REAL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_time ON signals(time)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_pair ON signals(pair_name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_status ON signals(status)')
"""

for fname in ['pairs_robot.py', 'pairs_robot_v2.py']:
    fpath = Path('/root/finlab/robots/' + fname)
    if not fpath.exists():
        print('NOT FOUND:', fpath)
        continue

    code = fpath.read_text()
    if 'CREATE TABLE IF NOT EXISTS signals' in code:
        print('SKIP (already has signals):', fname)
        continue

    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    bak = fpath.with_suffix('.py.bak_' + ts)
    shutil.copy2(str(fpath), str(bak))
    print('BACKUP:', bak.name)

    old = "    conn.commit()\n    conn.close()\n    print"
    new = signals_sql + "    conn.commit()\n    conn.close()\n    print"
    code = code.replace(old, new, 1)
    fpath.write_text(code)

    try:
        py_compile.compile(str(fpath), doraise=True)
        print('OK:', fname, 'py_compile passed')
    except py_compile.PyCompileError as e:
        print('ERROR:', fname, e)
        fpath.write_text(Path(str(bak)).read_text())
        print('ROLLED BACK:', fname)
        continue

print('DONE')
