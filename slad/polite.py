"""Run one command on the shared reference machine and give way to everybody else.

    python slad/polite.py TRIES COMMAND...

Somebody else needs the machine when
  - a connection from another computer to one of its model services is open, so a request is in progress,
  - the model server has finished a request from another computer a few seconds ago (its log),
  - a model process of the server is working, whoever asked it (we unload all models before we start),
  - the lock file of the previous project exists,
  - or the log cannot be read or a system tool fails: when in doubt, the machine is taken.

Before the start there must be three minutes without any of these. Then the agent that keeps a model warm is stopped (it comes back with the
next start of the machine; its owner no longer needs it), and the server's models are unloaded. We look again before each of these steps and
do not start unless the server confirms that its memory is free. During the run we look every three seconds. Use by somebody else pauses our
process. If it goes on for a minute, our process is ended and starts again when the machine is quiet. The command itself skips what it has
finished, so this costs at most one line of the experiment. If this program itself is killed, its command ends too. What we cannot see: a request that
begins and ends between two looks and is not in the log of the model server.

The lock file holds the numbers and starting times of this process and of its child, so a lock left behind by a crash is recognised and taken
over, and a stranger that got the same number later is left alone. A child does nothing before its number stands in the lock. The time of the
last sign of use is kept in a file beside the lock, so that the next piece of work knows what the one before it saw.
"""
import contextlib
import datetime
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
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


def output(*command, none=()):
    """What a small system tool prints, or None if it failed. none: exit codes that only mean "not found". Always in the same language, so that
    times can be compared."""
    try:
        p = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=30, env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout if p.returncode == 0 or p.returncode in none and not p.stderr.strip() else None


def born(pid):
    """When this process was started, or an empty text if there is none."""
    text = output("ps", "-o", "lstart=", "-p", str(pid), none=(1,))
    if text is None:
        raise SystemExit("cannot tell which processes are running")
    return text.strip()


def alive(who):
    """Is this still the process that was written into the lock?"""
    return bool(who) and born(who["pid"]) == who["born"] != ""


def end_on_signals():
    """The first signal ends this program in order. The next ones are not heard any more, because they would interrupt the clean-up."""
    mine = signal.SIGTERM, signal.SIGINT, signal.SIGHUP

    def leave(*_):
        for s in mine:
            signal.signal(s, signal.SIG_IGN)
        sys.exit(130)
    for s in mine:
        signal.signal(s, leave)


def end(process, seconds=20):
    """End a child for certain, also when it is paused: a stopped process sees no other signal before it goes on."""
    with contextlib.suppress(OSError):
        os.kill(process.pid, signal.SIGTERM)
        os.kill(process.pid, signal.SIGCONT)
    try:
        process.wait(seconds)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


@contextlib.contextmanager
def started(command, lock, seconds=20, **how):
    """Runs a command that begins its work only after its number stands in the lock, and that does not outlive us. A small shell waits at the other end of a
    pipe: if we end without a word, whatever killed us, it ends the command, also when that is paused. seconds: what the command gets to end in order."""
    process, leash = subprocess.Popen(["/bin/sh", "-c", 'read -r go && exec "$@" </dev/null', "sh", *map(str, command)], stdin=subprocess.PIPE, **how), None
    try:
        lock.child(process.pid)
        leash = subprocess.Popen(["/bin/sh", "-c", 'read -r word || { kill -TERM "$1"; kill -CONT "$1"; } 2>/dev/null', "sh", str(process.pid)],
                                 stdin=subprocess.PIPE, start_new_session=True)
        process.stdin.write(b"go\n")
        process.stdin.close()
        yield process
    finally:
        if process.poll() is None:
            end(process, seconds)
        if leash:
            leash.communicate(b"done\n")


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
                            if alive(old["child"]):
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


@contextlib.contextmanager
def locked(*folders):
    """One lock in every folder, always taken in the same order. Gives the first one, which will also name our child."""
    with contextlib.ExitStack() as stack:
        yield [stack.enter_context(Lock(f / "driver.lock")) for f in sorted({pathlib.Path(f).resolve() for f in folders})][0]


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


def sign():
    """Why the machine is taken at this moment, or None."""
    if OTHER.exists():
        return f"{OTHER.name} exists"
    # lsof ends with 1 also if just one of the ports has no connection
    connections, processes = output("lsof", "-nP", f"-iTCP:{PORTS}", "-sTCP:ESTABLISHED", none=(1,)), output("ps", "-Ao", "%cpu=,command=")
    if connections is None or not processes:
        return "the tools that show the use of the machine do not answer"
    for line in connections.splitlines()[1:]:
        ends = re.search(r"(\S+):(\d+)->(\S+):\d+", line)
        if ends and ends[2] in PORTS.split(",") and ends[3] not in ("127.0.0.1", "[::1]", ends[1]):
            return "a request from another computer is in progress"
    for line in processes.splitlines():
        cpu, _, command = line.strip().partition(" ")
        if re.search(MODELS, command) and float(cpu.replace(",", ".")) >= 5:
            return "the model server is working"
    return None


class Watch:
    """Remembers the last sign of use, whichever it was, also for the next piece of work. The log knows the past, the other signs are only seen while
    they last."""

    def __init__(self):
        self.seen = LOCK.with_name(LOCK.name + ".seen")
        self.last = self.seen.stat().st_mtime if self.seen.exists() else 0.0

    def busy(self, silence):
        """Why the machine is taken, or None if nobody else has used it for so many seconds."""
        why = sign()
        if why:
            self.last = time.time()
            self.seen.touch()
            os.utime(self.seen, (self.last, self.last))
            return why
        ago = min(time.time() - self.last, seconds_since_request())
        return f"somebody else used the machine {ago:.0f} s ago" if ago < silence else None


def unload(watch, silence):
    """Frees the memory that the server's models take, unless somebody has used the machine in the last seconds. True only if the server confirms that no
    model is left, or if nothing listens at its address: then there is no server that could hold one."""
    def loaded():
        models = json.load(urllib.request.urlopen(SERVER + "/api/ps", timeout=10))["models"]
        if not isinstance(models, list):
            raise ValueError("no list of models")
        return models
    try:
        for m in loaded():
            if watch.busy(silence):         # somebody may have come since we asked
                return False
            say("unloading", m["name"])
            body = json.dumps({"model": m["name"], "keep_alive": 0}).encode()
            urllib.request.urlopen(urllib.request.Request(SERVER + "/api/generate", body, {"Content-Type": "application/json"}),
                                   timeout=10).read()             # not longer, because our paused work may be holding memory that others need
        for _ in range(10):
            if not loaded():
                return True
            time.sleep(1)
        say("a model of the server stays in memory")
    except urllib.error.URLError as error:
        if isinstance(error.reason, ConnectionRefusedError):
            return True
        say("the model server does not answer")
    except (OSError, ValueError, KeyError, TypeError):
        say("the model server gives no clear answer")
    return False


def wait_until_quiet(watch):
    told = False
    while why := watch.busy(QUIET):
        if not told:
            say(why + ", waiting for", f"{QUIET:.0f} s of silence")
            told = True
        time.sleep(min(10, QUIET / 6))


def absent(agent):
    """True if the system says that there is no such agent, or if it is a system without agents. No answer is no proof."""
    if sys.platform != "darwin" and shutil.which("launchctl") is None:
        return True
    try:
        return subprocess.run(["launchctl", "print", agent], capture_output=True, timeout=30).returncode == 113        # "could not find service"
    except (OSError, subprocess.TimeoutExpired):
        return False


def make_room(watch):
    """Frees the memory. False if that fails or if somebody came meanwhile."""
    agent = f"gui/{os.getuid()}/{AGENT}"
    output("launchctl", "bootout", agent)
    if not absent(agent):
        say("cannot stop", AGENT, "which would load a model again")
        return False
    if watch.busy(QUIET) or not unload(watch, QUIET):
        return False
    time.sleep(2)
    return not watch.busy(QUIET)


def watched(command, lock, watch):
    """Exit code of the command, or None if we had to leave the machine to others."""
    with started(command, lock) as process:
        while process.poll() is None:
            time.sleep(3)
            why = watch.busy(9)
            if not why or process.poll() is not None:
                continue
            os.kill(process.pid, signal.SIGSTOP)
            began = time.time()
            say(why + ", paused")
            while watch.busy(SILENCE) or not unload(watch, SILENCE) or watch.busy(SILENCE):
                if time.time() - began >= PATIENCE:
                    end(process)
                    say("left the machine to the others")
                    return None
                time.sleep(3)
            os.kill(process.pid, signal.SIGCONT)
            say(f"resumed after {time.time() - began:.0f} s")
        return process.returncode


def main():
    tries, command = int(sys.argv[1]), sys.argv[2:]
    end_on_signals()
    with Lock(LOCK) as lock:
        watch, n = Watch(), 1
        while True:
            wait_until_quiet(watch)
            if not make_room(watch):
                time.sleep(QUIET / 6)
                continue
            say(f"try {n} of {tries}:", *command)
            code = watched(command, lock, watch)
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
