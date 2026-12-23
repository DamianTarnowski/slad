"""The program that shares the reference machine, tried with a made-up server log and very short waiting times.

    python -m unittest tests.test_polite        (macOS or Linux; the cases run side by side, about half a minute)

Nothing here touches the real model server: its address, log, lock and process names are all replaced.
"""
import concurrent.futures
import http.server
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "slad" / "polite.py"
TICK = "import sys,time\nfor i in range(int(sys.argv[2])):\n open(sys.argv[1],'a').write('x'); time.sleep(0.5)\n"


class Stage:
    """A private folder with a log that somebody last used an hour ago."""

    def __init__(self, folder, **extra):
        self.dir = pathlib.Path(folder)
        self.log, self.lock, self.other, self.ticks = (self.dir / n for n in ("log", "lock", "other", "ticks"))
        self.env = {**os.environ, "POLITE_LOG": str(self.log), "POLITE_LOCK": str(self.lock), "POLITE_OTHER": str(self.other),
                    "POLITE_PORTS": "59999", "POLITE_SERVER": "http://127.0.0.1:9", "POLITE_MODELS": "no such process", "POLITE_AGENT": "no.such.agent",
                    "POLITE_QUIET": "4", "POLITE_SILENCE": "4", "POLITE_PATIENCE": "12", **extra}
        self.use(3600)

    def use(self, ago=0):
        stamp = time.strftime("%Y/%m/%d - %H:%M:%S", time.localtime(time.time() - ago))
        with open(self.log, "a") as f:
            f.write(f'[GIN] {stamp} | 200 | 1.5s | 10.0.0.7 | POST "/api/chat"\n')

    def start(self, ticks=8, tries=1):
        with open(self.dir / "out", "a") as out:
            return subprocess.Popen([sys.executable, str(SCRIPT), str(tries), sys.executable, "-c", TICK, str(self.ticks), str(ticks)],
                                    env=self.env, stdout=out, stderr=subprocess.STDOUT)

    def text(self):
        return (self.dir / "out").read_text()

    def until(self, what, limit=40):
        t0 = time.time()
        while time.time() - t0 < limit:
            if what():
                return True
            time.sleep(0.2)
        raise AssertionError("waited in vain; output so far:\n" + self.text())

    def count(self):
        return len(self.ticks.read_text()) if self.ticks.exists() else 0

    def child(self):
        return json.loads(self.lock.read_text())["child"]["pid"]


def running(pid):
    state = subprocess.run(["ps", "-o", "state=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return bool(state) and not state.startswith("Z")


def plain_run(s):
    p = s.start()
    assert p.wait(60) == 0, s.text()
    assert s.count() == 8 and not s.lock.exists(), s.text()


def error_code_is_passed_on(s):
    p = subprocess.run([sys.executable, str(SCRIPT), "1", sys.executable, "-c", "raise SystemExit(7)"], env=s.env, timeout=60)
    assert p.returncode == 7 and not s.lock.exists()


def one_request_pauses(s):
    p = s.start(ticks=16)
    s.until(lambda: s.count() >= 2)
    s.use()
    s.until(lambda: "paused" in s.text())
    a = s.count()
    time.sleep(1.5)
    assert s.count() == a, "the command went on while paused"
    assert p.wait(60) == 0 and s.count() == 16 and "resumed" in s.text(), s.text()


def long_use_makes_us_leave(s):
    p = s.start(ticks=40)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    t0 = time.time()
    while "left the machine" not in s.text() and time.time() - t0 < 40:
        s.use()
        time.sleep(1)
    assert "left the machine" in s.text() and not running(pid), s.text()
    before = s.count()
    s.until(lambda: s.count() > before + 2)          # it starts again by itself, and this is not counted as a failed try
    p.terminate()
    assert p.wait(30) == 130


def stopped_while_paused(s):
    p = s.start(ticks=60)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    s.use()
    s.until(lambda: "paused" in s.text())
    p.send_signal(signal.SIGTERM)
    assert p.wait(30) == 130
    assert not running(pid) and not s.lock.exists(), "a frozen process or a lock stayed behind"


def lock_of_a_dead_run(s):
    p = s.start(ticks=60)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    p.kill()
    p.wait()
    assert running(pid) and s.lock.exists()
    q = s.start(ticks=4)
    assert q.wait(60) == 0, s.text()
    assert not running(pid) and not s.lock.exists(), s.text()


def strangers_with_our_numbers(s):
    """A lock from before a restart: the numbers in it now belong to somebody else's processes, which started at another time."""
    others = [subprocess.Popen(["sleep", "100"]) for _ in range(2)]
    try:
        owner, child = ({"pid": p.pid, "born": "Mon Jan  1 00:00:00 2024"} for p in others)
        s.lock.write_text(json.dumps({"owner": owner, "child": child}))
        plain_run(s)
        assert all(p.poll() is None for p in others), "somebody else's process was ended"
    finally:
        for p in others:
            p.kill()
            p.wait()


def broken_lock(s):
    s.lock.write_text('{"owner": {"pid"')
    plain_run(s)


def lock_of_a_living_run(s):
    p = s.start(ticks=20)
    s.until(lambda: s.count() >= 1)
    q = subprocess.run([sys.executable, str(SCRIPT), "1", "true"], env=s.env, capture_output=True, text=True, timeout=30)
    assert q.returncode != 0 and "holds" in q.stderr, q
    assert p.wait(60) == 0


def lock_of_the_other_project(s):
    p = s.start(ticks=12)
    s.until(lambda: s.count() >= 2)
    s.other.write_text("")
    s.until(lambda: "paused" in s.text())
    s.other.unlink()
    assert p.wait(60) == 0 and s.count() == 12, s.text()


def silence_counts_from_the_last_sign(s):
    """The log says that the last request was an hour ago, but the other project held the machine until just now."""
    s.other.write_text("")
    p = s.start()
    s.until(lambda: "waiting" in s.text())
    time.sleep(2)
    s.other.unlink()
    t0 = time.time()
    s.until(lambda: s.count() >= 1)
    assert time.time() - t0 >= 3, f"started {time.time() - t0:.1f} s after the last use, 4 s of silence are asked for"
    assert p.wait(60) == 0


def a_model_that_stays_in_memory(s):
    """The server frees its memory only when it is asked for the third time."""
    asked = []

    class Server(http.server.BaseHTTPRequestHandler):
        def answer(self, x):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(x).encode())

        def do_GET(self):
            self.answer({"models": [{"name": "large"}] if len(asked) < 3 else []})

        def do_POST(self):
            asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            assert s.count() == 0, "the command was started while the memory was still taken"
            self.answer({})

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        s.env["POLITE_SERVER"] = f"http://127.0.0.1:{server.server_port}"
        p = s.start()
        assert p.wait(90) == 0 and s.count() == 8, s.text()
        assert asked == [{"model": "large", "keep_alive": 0}] * 3 and s.text().count("stays in memory") == 2, s.text()
    finally:
        server.shutdown()
        server.server_close()


def no_log_means_taken(s):
    s.log.unlink()
    p = s.start()
    time.sleep(9)
    assert p.poll() is None and s.count() == 0 and "waiting" in s.text(), s.text()
    p.terminate()
    assert p.wait(30) == 130 and not s.lock.exists()


def open_connection_counts(s):
    """Port 22 of a machine we are logged in to from elsewhere has a connection from another computer."""
    if "SSH_CONNECTION" not in os.environ:
        return
    s.env["POLITE_PORTS"] = "22"
    p = s.start()
    time.sleep(9)
    assert s.count() == 0 and "in progress" in s.text(), s.text()
    p.terminate()
    p.wait(30)


CASES = (plain_run, error_code_is_passed_on, one_request_pauses, long_use_makes_us_leave, stopped_while_paused, lock_of_a_dead_run,
         strangers_with_our_numbers, broken_lock, lock_of_a_living_run, lock_of_the_other_project, silence_counts_from_the_last_sign,
         a_model_that_stays_in_memory, no_log_means_taken, open_connection_counts)


@unittest.skipIf(os.name == "nt", "needs POSIX signals")
class Polite(unittest.TestCase):
    def test_all_cases_side_by_side(self):
        with tempfile.TemporaryDirectory() as d, concurrent.futures.ThreadPoolExecutor(len(CASES)) as pool:
            jobs = {}
            for case in CASES:
                (pathlib.Path(d) / case.__name__).mkdir()
                jobs[case.__name__] = pool.submit(case, Stage(pathlib.Path(d) / case.__name__))
            for name, job in jobs.items():
                with self.subTest(name):
                    job.result()


if __name__ == "__main__":
    unittest.main()
