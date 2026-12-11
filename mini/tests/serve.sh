#!/bin/bash
# Serves the mini game (mini/, this folder's parent) on http://localhost:8770 for the test scripts. Safe to run again.
code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8770/index.html)
if [ "$code" != "200" ]; then
  cd "$(dirname "$0")/.." && nohup python3 -m http.server 8770 >/tmp/http_mini.log 2>&1 &
  sleep 1
fi
