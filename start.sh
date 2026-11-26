#!/bin/bash
# Supervisor launcher for dc-chat.
# Runs the script under a restart loop (a simple alternative to systemd
# on hosts without a user bus). For a systemd setup, see the unit
# example in README.md instead.
cd "$(dirname "$0")"
while true; do
  echo "[start.sh] starting dc-chat $(date -Is)" >> dc-chat-supervisor.log
  venv/bin/python main.py >> dc-chat.log 2>&1
  echo "[start.sh] exited ($?), restarting in 5s $(date -Is)" >> dc-chat-supervisor.log
  sleep 5
done
