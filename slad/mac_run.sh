#!/bin/sh
# Run one command on the shared Mac mini with the GPU memory free.
#
#   nohup sh mac_run.sh TRIES COMMAND... > log 2>&1 &
#
# Other projects may use the local model server, and they come first: before every try we wait until nobody outside this
# machine has sent it a request for three minutes. Then the server's models are unloaded and the agent that keeps one of
# them warm is stopped (it comes back by itself after a restart of the machine). If somebody loads a model during our run
# and the run dies for lack of memory, it is tried again; finished lines are skipped.

TRIES=$1; shift
SERVER=http://127.0.0.1:11434
LOG="$HOME/ollama/logs/ollama.log"
LOCK="$HOME/slad/run.lock"
PY="$HOME/zakwas/venv/bin/python"

stamp() { date '+%F %T'; }

idle_seconds() {
  tail -c 300000 "$LOG" 2>/dev/null | "$PY" -c '
import datetime, re, sys, time
last = None
for m in re.finditer(r"\[GIN\] (\d{4}/\d\d/\d\d) - (\d\d:\d\d:\d\d) \|[^|]*\|[^|]*\|\s*(\S+) \|\s*POST", sys.stdin.buffer.read().decode("utf-8", "replace")):
    if m.group(3) not in ("127.0.0.1", "::1"):
        last = m
print(999999 if last is None else int(time.time() - datetime.datetime.strptime(last.group(1) + " " + last.group(2), "%Y/%m/%d %H:%M:%S").timestamp()))'
}

if ! mkdir "$LOCK" 2>/dev/null; then echo "[mac_run] another run holds $LOCK"; exit 3; fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
trap 'exit 130' INT TERM HUP

n=1
while :; do
  while s=$(idle_seconds); [ "${s:-0}" -lt 180 ]; do
    echo "[mac_run] $(stamp) the model server was used $s s ago, waiting"; sleep 60
  done
  launchctl bootout "gui/$(id -u)/com.ollama.warm-26b" 2>/dev/null
  for m in $(curl -s --max-time 10 $SERVER/api/ps | "$PY" -c 'import json,sys; [print(x["name"]) for x in json.load(sys.stdin).get("models", [])]'); do
    echo "[mac_run] $(stamp) unloading $m"
    curl -s -o /dev/null --max-time 60 -X POST $SERVER/api/generate -H 'Content-Type: application/json' -d "{\"model\":\"$m\",\"keep_alive\":0}"
  done
  sleep 3
  echo "[mac_run] $(stamp) try $n of $TRIES: $*"
  "$@"; code=$?
  echo "[mac_run] $(stamp) exit code $code"
  [ $code -eq 0 ] && exit 0
  [ $n -ge "$TRIES" ] && exit $code
  n=$((n + 1)); sleep 30
done
