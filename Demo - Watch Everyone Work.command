#!/bin/bash
# Double-click to play the 'everyone works' demo in Agent Studio.
cd "$(dirname "$0")" || exit 1
# make sure the studio is running, then bring it to the front
if ! curl -s -o /dev/null --max-time 1 http://localhost:4173/ ; then
  nohup python3 server.py >/tmp/agent-studio.log 2>&1 &
  sleep 1
fi
open http://localhost:4173
exec python3 demo.py
