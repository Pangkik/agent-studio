#!/bin/bash
# Started automatically by the Claude Code SessionStart hook.
# Brings Agent Studio up if it isn't already running — and only opens the
# browser the first time, so repeated sessions don't stack duplicate tabs.
cd "$(dirname "$0")" || exit 0
if ! curl -s -o /dev/null --max-time 1 http://localhost:4173/ ; then
  nohup python3 server.py >/tmp/agent-studio.log 2>&1 &
fi
exit 0
