#!/bin/sh
# Run one command on the shared reference machine, giving way to everybody else.
#
#   sh mac_run.sh TRIES COMMAND...
#
# Other projects use the model server of this machine and they come first:
#  - before the start we wait until nobody outside this machine has used the server for three minutes, then unload its models
#    and stop the agent that keeps one of them warm (it comes back by itself after a restart of the machine);
#  - during the run the server's log is checked every few seconds. A single outside request pauses our process; if the outside use
#    goes on for a minute, our process is ended and the command starts again when the machine is quiet.
# Finished lines are skipped by the command itself, so a restart costs at most one line.

TRIES=$1; shift
SERVER=http://127.0.0.1:11434
LOG="$HOME/ollama/logs/ollama.log"
LOCK="$HOME/slad/run.lock"
OTHER="$HOME/zakwas/bez-gemmy.lock"
PY="$HOME/zakwas/venv/bin/python"

say() { echo "[mac_run] $(date '+%F %T') $*"; }

idle_seconds() {   # since the last request that came from another machine
  tail -c 60000 "$LOG" 2>/dev/null | "$PY" -c '
import datetime, re, sys, time
last = None
for m in re.finditer(r"\[GIN\] (\d{4}/\d\d/\d\d) - (\d\d:\d\d:\d\d) \|[^|]*\|[^|]*\|\s*(\S+) \|\s*POST", sys.stdin.buffer.read().decode("utf-8", "replace")):
    if m.group(3) not in ("127.0.0.1", "::1"):
        last = m
print(999999 if last is None else int(time.time() - datetime.datetime.strptime(last.group(1) + " " + last.group(2), "%Y/%m/%d %H:%M:%S").timestamp()))'
}

unload() {
  for m in $(curl -s --max-time 10 $SERVER/api/ps | "$PY" -c 'import json,sys; [print(x["name"]) for x in json.load(sys.stdin).get("models", [])]'); do
    say "unloading $m"
    curl -s -o /dev/null --max-time 60 -X POST $SERVER/api/generate -H 'Content-Type: application/json' -d "{\"model\":\"$m\",\"keep_alive\":0}"
  done
}

quiet() {   # wait for three silent minutes
  told=
  while s=$(idle_seconds); [ "${s:-0}" -lt 180 ] || [ -e "$OTHER" ]; do
    [ -z "$told" ] && say "the model server was used $s s ago, waiting for three quiet minutes" && told=1
    sleep 15
  done
}

watched() {
  "$@" & pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep 4
    [ "$(idle_seconds)" -ge 9 ] && continue
    kill -STOP $pid 2>/dev/null || break
    say "somebody needs the machine, paused"
    t=0
    while :; do
      sleep 5; t=$((t + 5))
      if [ "$(idle_seconds)" -ge 30 ]; then
        unload; kill -CONT $pid; say "resumed after $t s"; break
      fi
      if [ $t -ge 60 ]; then
        kill -CONT $pid; kill -TERM $pid; wait $pid 2>/dev/null; say "left the machine to the others"; return 75
      fi
    done
  done
  wait $pid
}

if ! mkdir "$LOCK" 2>/dev/null; then say "another run holds $LOCK"; exit 3; fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
trap 'kill -TERM $pid 2>/dev/null; exit 130' INT TERM HUP

n=1
while :; do
  quiet
  launchctl bootout "gui/$(id -u)/com.ollama.warm-26b" 2>/dev/null
  unload; sleep 2
  say "try $n of $TRIES: $*"
  watched "$@"; code=$?
  say "exit code $code"
  [ $code -eq 0 ] && exit 0
  [ $code -eq 75 ] && continue
  [ $n -ge "$TRIES" ] && exit $code
  n=$((n + 1)); sleep 20
done
