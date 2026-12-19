#!/bin/bash
# Загружает WORK_LOG.md в базу знаний Open WebUI (FinLab Project)
API_KEY="sk-1c18b8ae94dc4f698c4d9863ce3d5988"
KB_ID="be6bdcd5-91ab-42b7-8fc8-aeae2873a3c1"
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -F "file=@/root/finlab/WORK_LOG.md" \
  -F "metadata={\"knowledge_id\": \"$KB_ID\"}" \
  "http://localhost:3000/api/v1/files/" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('WORK_LOG:', d.get('id'), d.get('data',{}).get('status'))"
