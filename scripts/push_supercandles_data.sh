#!/bin/bash
cd /root/finlab/data/supercandles
git config user.email "archakov@finlab.ru"
git config user.name "FinLabPy Bot"
git add -f *.parquet
git commit -m "Daily update $(date +%Y-%m-%d)" 2>/dev/null || echo "No changes"
git push origin master 2>&1
echo "[$(date)] Push completed"
