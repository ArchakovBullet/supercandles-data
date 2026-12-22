#!/bin/bash
API_KEY="${OWUI_API_KEY:-sk-1c18b8ae94dc4f698c4d9863ce3d5988}"
KB_ID="be6bdcd5-91ab-42b7-8fc8-aeae2873a3c1"
# Последний daily
LAST_DAILY=$(ls -t /root/finlab/logs/ai_daily/*.md 2>/dev/null | head -1)
if [ -n "$LAST_DAILY" ]; then
  curl -s -X POST -H "Authorization: Bearer $API_KEY" \
    -F "file=@$LAST_DAILY" \
    -F "metadata={\"knowledge_id\": \"$KB_ID\"}" \
    "http://localhost:3000/api/v1/files/" > /dev/null
fi
# Последний weekly
LAST_WEEKLY=$(ls -t /root/finlab/logs/ai_weekly/*.md 2>/dev/null | head -1)
if [ -n "$LAST_WEEKLY" ]; then
  curl -s -X POST -H "Authorization: Bearer $API_KEY" \
    -F "file=@$LAST_WEEKLY" \
    -F "metadata={\"knowledge_id\": \"$KB_ID\"}" \
    "http://localhost:3000/api/v1/files/" > /dev/null
fi
