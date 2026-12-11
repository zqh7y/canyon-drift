#!/bin/bash
# Serves the classic game (classic/, this folder's parent) on http://localhost:8765 for the test scripts. Safe to run again.
code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8765/index.html)
if [ "$code" != "200" ]; then
  cd "$(dirname "$0")/.." && nohup python3 -m http.server 8765 >/tmp/http.log 2>&1 &
  sleep 1
fi
