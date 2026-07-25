#!/bin/bash
# Double-click this file to open Agent Studio.
cd "$(dirname "$0")" || exit 1
exec python3 server.py
