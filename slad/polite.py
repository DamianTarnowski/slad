"""Run one command on the shared reference machine and give way to everybody else.

    python slad/polite.py TRIES COMMAND...

Somebody else needs the machine when
  - a connection from another computer to one of its model services is open, so a request is in progress,
  - the model server has finished a request from another computer a few seconds ago (its log),
  - a model process of the server is working, whoever asked it (we unload all models before we start),
  - the lock file of the previous project exists,
  - or the log cannot be read: when in doubt, the machine is taken.

Before the start there must be three minutes without any of these. Then the server's models are unloaded, and the agent that keeps
one of them warm is stopped (it comes back with the next start of the machine). During the run we look every three seconds. Use by
somebody else pauses our process. If it goes on for a minute, our process is ended and starts again when the machine is quiet. The
command itself skips what it has finished, so this costs at most one line of the experiment.

The lock file holds the numbers of this process and of its child, so a lock left behind by a crash is recognised and taken over.
"""
import contextlib
import datetime
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
import urllib.request

HOME = pathlib.Path.home()
LOG = pathlib.Path(os.environ.get("POLITE_LOG", HOME / "ollama/logs/ollama.log"))
LOCK = pathlib.Path(os.environ.get("POLITE_LOCK", HOME / "slad/run.lock"))
OTHER = pathlib.Path(os.environ.get("POLITE_OTHER", HOME / "zakwas/bez-gemmy.lock"))
PORTS = os.environ.get("POLITE_PORTS", "11434,11435,11446")   # language models, speech recognition, reranking
QUIET = float(os.environ.get("POLITE_QUIET", 180))       # seconds of silence before a start
SILENCE = float(os.environ.get("POLITE_SILENCE", 30))    # seconds of silence before a paused run goes on
PATIENCE = float(os.environ.get("POLITE_PATIENCE", 60))  # seconds of use after which we leave
SERVER = os.environ.get("POLITE_SERVER", "http://127.0.0.1:11434")
MODELS = os.environ.get("POLITE_MODELS", r"/(ollama runner|llama-server) ")
STAMP = re.compile(rb"\[GIN\] (\d{4}/\d\d/\d\d - \d\d:\d\d:\d\d) \|[^|]*\|[^|]*\|\s*(\S+) \|\s*(\w+)")


def say(*words):
    print("[polite]", time.strftime("%F %T"), *words, flush=True)


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, TypeError):
        return False


def end(process):
    """End a child for certain, also when it is paused: a stopped process sees no other signal before it goes on."""
    with contextlib.suppress(OSError):
        os.kill(process.pid, signal.SIGTERM)
        os.kill(process.pid, signal.SIGCONT)
    try:
        process.wait(20)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


class Lock:
    """A file that names its owner. A lock whose owner is dead is taken over, and the owner's orphaned child is ended first."""

    def __init__(self, path):
        self.path = pathlib.Path(path)

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(3):
            try:
                with open(self.path, "x", encoding="utf-8") as f:
                    json.dump({"pid": os.getpid()}, f)
                return self
            except FileExistsError:
                try:
                    old = json.loads(self.path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    old = {}
                if alive(old.get("pid")):
                    raise SystemExit(f"another run (process {old['pid']}) holds {self.path}")
                if alive(old.get("child")):
                    say(f"ending process {old['child']}, left behind by a dead run")
                    os.kill(old["child"], signal.SIGTERM)
                    os.kill(old["child"], signal.SIGCONT)
                    time.sleep(5)
                self.path.unlink(missing_ok=True)
        raise SystemExit(f"cannot take {self.path}")

    def child(self, pid):
        self.path.write_text(json.dumps({"pid": os.getpid(), "child": pid}), encoding="utf-8")

    def __exit__(self, *_):
        self.path.unlink(missing_ok=True)


def seconds_since_request():
    """Since the model server finished the last request from another computer. 0 if the log cannot be read."""
    try:
        with open(LOG, "rb") as f:
            f.seek(max(0, LOG.stat().st_size - 200_000))
            rows = STAMP.findall(f.read())
        when = lambda raw: datetime.datetime.strptime(raw.decode(), "%Y/%m/%d - %H:%M:%S").timestamp()
        outside = [when(t) for t, who, method in rows if method == b"POST" and who not in (b"127.0.0.1", b"::1")]
        if outside:
            return time.time() - outside[-1]
        # no outside request in this part of the log: it was silent at least since the part begins
        return time.time() - (when(rows[0][0]) if rows else LOG.stat().st_mtime)
    except (OSError, ValueError):
        return 0.0


def output(*command):
    return subprocess.run(command, capture_output=True, text=True, errors="replace").stdout


def in_use(silence):
    """Why the machine is taken, or None. silence: how many seconds the last finished request must lie back."""
    if OTHER.exists():
        return f"{OTHER.name} exists"
    for line in output("lsof", "-nP", f"-iTCP:{PORTS}", "-sTCP:ESTABLISHED").splitlines()[1:]:
        ends = re.search(r"(\S+):(\d+)->(\S+):\d+", line)
        if ends and ends[2] in PORTS.split(",") and ends[3] not in ("127.0.0.1", "[::1]", ends[1]):
            return "a request from another computer is in progress"
    for line in output("ps", "-Ao", "%cpu=,command=").splitlines():
        cpu, _, command = line.strip().partition(" ")
        if re.search(MODELS, command) and float(cpu.replace(",", ".")) >= 5:
            return "the model server is working"
    ago = seconds_since_request()
    return f"the model server was used {ago:.0f} s ago" if ago < silence else None


def unload():
    with contextlib.suppress(OSError, ValueError):
        loaded = json.load(urllib.request.urlopen(SERVER + "/api/ps", timeout=10)).get("models", [])
        for m in loaded:
            say("unloading", m["name"])
            body = json.dumps({"model": m["name"], "keep_alive": 0}).encode()
            urllib.request.urlopen(urllib.request.Request(SERVER + "/api/generate", body, {"Content-Type": "application/json"}),
                                   timeout=60).read()


def wait_until_quiet():
    since, told = time.time(), False
    while True:
        why = in_use(QUIET)
        if why:
            since = time.time()
            if not told:
                say(why + ", waiting for", f"{QUIET:.0f} s of silence")
                told = True
        elif seconds_since_request() >= QUIET or time.time() - since >= QUIET:
            return
        time.sleep(min(10, QUIET / 6))


def watched(command, lock):
    """Exit code of the command, or None if we had to leave the machine to others."""
    process = subprocess.Popen(command)
    lock.child(process.pid)
    try:
        while process.poll() is None:
            time.sleep(3)
            why = in_use(9)
            if not why or process.poll() is not None:
                continue
            os.kill(process.pid, signal.SIGSTOP)
            began = time.time()
            say(why + ", paused")
            while in_use(SILENCE):
                if time.time() - began >= PATIENCE:
                    end(process)
                    say("left the machine to the others")
                    return None
                time.sleep(3)
            unload()
            os.kill(process.pid, signal.SIGCONT)
            say(f"resumed after {time.time() - began:.0f} s")
        return process.returncode
    finally:
        if process.poll() is None:
            end(process)


def main():
    tries, command = int(sys.argv[1]), sys.argv[2:]
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit(130))
    with Lock(LOCK) as lock:
        n = 1
        while True:
            wait_until_quiet()
            subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/com.ollama.warm-26b"], capture_output=True)
            unload()
            time.sleep(2)
            say(f"try {n} of {tries}:", *command)
            code = watched(command, lock)
            say("exit code", code)
            if code == 0:
                return
            if code is not None:
                if n >= tries:
                    raise SystemExit(code)
                n += 1
                time.sleep(20)


if __name__ == "__main__":
    main()
