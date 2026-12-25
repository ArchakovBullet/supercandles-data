#!/bin/bash
cd /root/finlab
git add -A
git commit -m "Auto-commit $(date +%Y-%m-%d_%H:%M)" 2>/dev/null
git push origin master 2>&1
