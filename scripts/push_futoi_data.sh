#!/bin/bash
DATA_REPO="/root/futoi-data"
if [ ! -d "$DATA_REPO/.git" ]; then
    git clone git@github.com:ArchakovBullet/futoi-data.git "$DATA_REPO" 2>&1
fi
cd "$DATA_REPO"
git config user.email "archakov@finlab.ru"
git config user.name "FinLabPy Bot"
cp /root/finlab/data/futoi_1h/futoi_1h.parquet ./ 2>/dev/null
mkdir -p futoi
cp /root/finlab/data/futoi/*.parquet futoi/ 2>/dev/null
git add -A
git commit -m "Auto-update $(date +%Y-%m-%d_%H:%M)" 2>/dev/null || echo "Нет изменений"
git push origin main 2>&1
echo "[$(date)] Готово"
