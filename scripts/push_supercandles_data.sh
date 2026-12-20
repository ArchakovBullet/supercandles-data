#!/bin/bash
cd /root/finlab-data
git add -f supercandles/*.parquet
git commit -m "Supercandles update $(date +%Y-%m-%d_%H:%M)" 2>/dev/null
git push origin master 2>&1
echo "[$(date)] Push completed"
