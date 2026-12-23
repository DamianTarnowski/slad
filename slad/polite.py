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

The lock file holds the numbers and starting times of this process and of its child, so a lock left behind by a crash is recognised and taken
over, and a stranger that got the same number later is left alone.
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
AGENT = os.environ.get("POLITE_AGENT", "com.ollama.warm-26b")    # loads a model again and again, so it is switched off while we run
MODELS = os.environ.get("POLITE_MODELS", r"/(ollama runner|llama-server) ")
STAMP = re.compile(rb"\[GIN\] (\d{4}/\d\d/\d\d - \d\d:\d\d:\d\d) \|[^|]*\|[^|]*\|\s*(\S+) \|\s*(\w+)")


def say(*words):
    print("[polite]", time.strftime("%F %T"), *words, flush=True)


def output(*command):
    """What a small system tool prints, or None if it cannot answer. Always in the same language, so that times can be compared."""
    try:
        return subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=30, env={**os.environ, "LC_ALL": "C"}).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None


def born(pid):
    """When this process was started, or an empty text if there is none."""
    text = output("ps", "-o", "lstart=", "-p", str(pid))
    if text is None:
        raise SystemExit("cannot tell which processes are running")
    return text.strip()


def alive(who):
    """Is this still the process that was written into the lock?"""
    return bool(who) and born(who["pid"]) == who["born"] != ""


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
        self.path, self.me = pathlib.Path(path), {"pid": os.getpid(), "born": born(os.getpid())}

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(3):
            try:
                with open(self.path, "x", encoding="utf-8") as f:
                    json.dump({"owner": self.me}, f)
                return self
            except FileExistsError:
                try:
                    old = json.loads(self.path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    old = {}
                if alive(old.get("owner")):
                    raise SystemExit(f"another run (process {old['owner']['pid']}) holds {self.path}")
                if alive(old.get("child")):
                    pid = old["child"]["pid"]
                    say(f"ending process {pid}, left behind by a dead run")
                    for s in (signal.SIGTERM, signal.SIGCONT):
                        with contextlib.suppress(OSError):
                            os.kill(pid, s)
                    for _ in range(20):
                        if not alive(old["child"]):
                            break
                        time.sleep(1)
                    else:
                        raise SystemExit(f"process {pid} does not end")
                self.path.unlink(missing_ok=True)
        raise SystemExit(f"cannot take {self.path}")

    def child(self, pid):
        new = self.path.with_name(self.path.name + ".new")
        new.write_text(json.dumps({"owner": self.me, "child": {"pid": pid, "born": born(pid)}}), encoding="utf-8")
        os.replace(new, self.path)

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


def in_use(silence):
    """Why the machine is taken, or None. silence: how many seconds the last finished request must lie back."""
    if OTHER.exists():
        return f"{OTHER.name} exists"
    connections, processes = output("lsof", "-nP", f"-iTCP:{PORTS}", "-sTCP:ESTABLISHED"), output("ps", "-Ao", "%cpu=,command=")
    if connections is None or processes is None:
        return "the tools that show the use of the machine do not answer"
    for line in connections.splitlines()[1:]:
        ends = re.search(r"(\S+):(\d+)->(\S+):\d+", line)
        if ends and ends[2] in PORTS.split(",") and ends[3] not in ("127.0.0.1", "[::1]", ends[1]):
            return "a request from another computer is in progress"
    for line in processes.splitlines():
        cpu, _, command = line.strip().partition(" ")
        if re.search(MODELS, command) and float(cpu.replace(",", ".")) >= 5:
            return "the model server is working"
    ago = seconds_since_request()
    return f"the model server was used {ago:.0f} s ago" if ago < silence else None


def unload():
    """Frees the memory that the server's models take. False if some stay. A server that does not answer has none."""
    loaded = lambda: json.load(urllib.request.urlopen(SERVER + "/api/ps", timeout=10)).get("models", [])
    with contextlib.suppress(OSError, ValueError):
        for m in loaded():
            say("unloading", m["name"])
            body = json.dumps({"model": m["name"], "keep_alive": 0}).encode()
            urllib.request.urlopen(urllib.request.Request(SERVER + "/api/generate", body, {"Content-Type": "application/json"}),
                                   timeout=60).read()
        for _ in range(10):
            if not loaded():
                return True
            time.sleep(1)
        return False
    return True


def wait_until_quiet():
    """Until QUIET seconds have passed since the last sign of use, whichever it was. The log knows the past, the other signs are only seen while
    they last."""
    seen, told = 0.0, False
    while True:
        why = in_use(0)
        if why:
            seen = time.time()
        elif time.time() - seen >= QUIET:
            why = in_use(QUIET)
            if not why:
                return
        if why and not told:
            say(why + ", waiting for", f"{QUIET:.0f} s of silence")
            told = True
        time.sleep(min(10, QUIET / 6))


def watched(command, lock):
    """Exit code of the command, or None if we had to leave the machine to others."""
    process = subprocess.Popen(command)
    try:
        lock.child(process.pid)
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
            output("launchctl", "bootout", f"gui/{os.getuid()}/{AGENT}")
            if not unload():
                say("a model of the server stays in memory")
                time.sleep(QUIET / 6)
                continue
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
