"""The program that shares the reference machine, tried with a made-up server log and very short waiting times.

    python -m unittest tests.test_polite        (macOS or Linux; the cases run side by side, about half a minute)

Nothing here touches the real model server: its address, log, lock and process names are all replaced.
"""
import concurrent.futures
import contextlib
import http.server
import io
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
from unittest import mock

from slad import polite

SCRIPT = pathlib.Path(polite.__file__).resolve()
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
    s.until(lambda: s.use() or "paused" in s.text())            # the last request is then less than a second old, so the pause goes on for a while
    time.sleep(.5)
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


def killed_run_takes_its_command_along(s):
    p = s.start(ticks=60)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    p.kill()
    p.wait()
    s.until(lambda: not running(pid), 15)
    assert s.lock.exists()
    q = s.start(ticks=4)                             # the next one takes the lock over
    assert q.wait(60) == 0 and not s.lock.exists(), s.text()


def a_second_signal_does_not_disturb_the_end(s):
    """The command takes three seconds to end. Whoever loses patience meanwhile must not make us leave it behind."""
    slow = "import signal, sys, time\nsignal.signal(signal.SIGTERM, lambda *_: (time.sleep(3), sys.exit()))\n" + TICK
    with open(s.dir / "out", "a") as out:
        p = subprocess.Popen([sys.executable, str(SCRIPT), "1", sys.executable, "-c", slow, str(s.ticks), "60"], env=s.env, stdout=out, stderr=subprocess.STDOUT)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    for sig in (signal.SIGTERM, signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        p.send_signal(sig)
        time.sleep(.4)
    assert running(pid) and s.lock.exists()
    assert p.wait(30) == 130 and not running(pid) and not s.lock.exists(), s.text()


def killed_while_paused(s):
    p = s.start(ticks=60)
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    s.until(lambda: s.use() or "paused" in s.text())
    p.kill()
    p.wait()
    s.until(lambda: not running(pid), 15)
    assert "resumed" not in s.text(), s.text()


def nothing_stays_behind(s):
    """The small shell that waits for our death goes when the command is finished, not when we are. It could end a stranger with the same number later."""
    code = ("import subprocess, sys; sys.path.insert(0, sys.argv[1])\nfrom slad import polite\n"
            "guards = lambda: [x for x in subprocess.run(['ps', '-Ao', 'command='], capture_output=True, text=True).stdout.splitlines() if x.endswith(f' sh {p.pid}')]\n"
            "class Lock:\n def child(self, pid):\n  pass\n"
            "with polite.started(['sleep', '1'], Lock()) as p:\n during = len(guards())\n p.wait()\nprint(during, len(guards()), p.returncode)\n"
            "with polite.started(['sleep', '60'], Lock()) as p:\n pass\nprint(len(guards()), p.returncode)")
    r = subprocess.run([sys.executable, "-c", code, str(SCRIPT.parent.parent)], capture_output=True, text=True, timeout=30)
    assert r.stdout.split() == ["1", "0", "0", "0", "-15"], r


def orphan_of_a_dead_run(s):
    """A lock whose owner is dead while its command is still running, as after the end of both guards."""
    pid = int(subprocess.run(["/bin/sh", "-c", "sleep 100 >/dev/null 2>&1 & echo $!"], capture_output=True, text=True).stdout)
    try:
        s.lock.write_text(json.dumps({"owner": {"pid": pid, "born": "Mon Jan  1 00:00:00 2024"}, "child": {"pid": pid, "born": polite.born(pid)}}))
        plain_run(s)
        assert not running(pid) and "left behind by a dead run" in s.text(), s.text()
    finally:
        if running(pid):
            os.kill(pid, signal.SIGKILL)


def a_killed_driver_takes_everything_along(s):
    """e00b.py starts polite.py, which starts the work."""
    code = ("import sys; sys.path.insert(0, sys.argv[1])\nfrom slad import e00b, polite\n"
            "d = e00b.Driver('model', sys.argv[2], [sys.executable, sys.argv[1] + '/slad/polite.py', '1'])\nd.out.mkdir(parents=True, exist_ok=True)\n"
            "polite.end_on_signals()\nwith polite.locked(d.work, d.out) as d.lock:\n d.run('-c', *sys.argv[3:])\nprint('all is done')")

    def drive(*work):
        with open(s.dir / "out", "a") as out:
            return subprocess.Popen([sys.executable, "-c", code, str(SCRIPT.parent.parent), str(s.dir / "work"), *map(str, work)], env=s.env, stdout=out, stderr=subprocess.STDOUT)
    p = drive(TICK, s.ticks, 60)
    s.until(lambda: s.count() >= 2)
    pid, guard = s.child(), json.loads(s.lock.read_text())["owner"]["pid"]
    p.kill()
    p.wait()
    s.until(lambda: not running(pid) and not running(guard), 30)
    assert not s.lock.exists() and "all is done" not in s.text(), s.text()
    s.ticks.unlink()
    p = drive(TICK, s.ticks, 4)
    assert p.wait(60) == 0 and s.count() == 4 and "all is done" in s.text(), s.text()
    p = drive("raise SystemExit(7)")
    assert p.wait(60) == 1 and "STOP: -c ended with code 7" in s.text(), s.text()
    assert not list((s.dir / "work").rglob("driver.lock"))
    s.ticks.unlink()
    p = drive("import signal; signal.signal(signal.SIGTERM, signal.SIG_IGN)\n" + TICK, s.ticks, 200)       # it has to be killed, which polite.py does after 20 s
    s.until(lambda: s.count() >= 2)
    pid = s.child()
    p.terminate()
    assert p.wait(60) == 130 and not running(pid) and not s.lock.exists(), s.text()


def a_killed_driver_stops_building(s):
    """Lines are built without polite.py, because that takes no time. A builder that outlives its driver could overwrite the lines of the next one."""
    (s.dir / "slad").mkdir()
    (s.dir / "slad" / "__init__.py").touch()
    (s.dir / "slad" / "slow.py").write_text("import sys, time\nfor _ in range(60):\n open(sys.argv[1] + '/ticks', 'a').write('x'); time.sleep(.5)\n")
    code = ("import pathlib, sys; sys.path.insert(0, sys.argv[1])\nfrom slad import e00b, polite\n"
            "d = e00b.Driver('model', sys.argv[2], [sys.executable, sys.argv[1] + '/slad/polite.py', '1'])\ne00b.ROOT = d.work\n"
            "with polite.locked(d.work) as d.lock:\n d.build('slow', ['line-001'])")
    p = subprocess.Popen([sys.executable, "-c", code, str(SCRIPT.parent.parent), str(s.dir)])
    s.until(lambda: s.count() >= 2)
    pid = json.loads((s.dir / "driver.lock").read_text())["child"]["pid"]
    p.kill()
    p.wait()
    s.until(lambda: not running(pid), 15)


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


@contextlib.contextmanager
def model_server(s, models, asked, status=lambda: 200):
    """A server that says which models are loaded and is asked to unload them."""
    class Server(http.server.BaseHTTPRequestHandler):
        def answer(self, x):
            self.send_response(status())
            self.end_headers()
            self.wfile.write(json.dumps(x).encode())

        def do_GET(self):
            names = models()
            self.answer({} if names is None else {"models": [{"name": n} for n in names]})

        def do_POST(self):
            asked.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            assert s.count() == 0, "the command was started while the memory was still taken"
            self.answer({})

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    s.env["POLITE_SERVER"] = f"http://127.0.0.1:{server.server_port}"
    try:
        yield
    finally:
        server.shutdown()
        server.server_close()


def a_model_that_stays_in_memory(s):
    """The server frees its memory only when it is asked for the third time."""
    asked = []
    with model_server(s, lambda: ["large"] if len(asked) < 3 else [], asked):
        p = s.start()
        assert p.wait(90) == 0 and s.count() == 8, s.text()
        assert asked == [{"model": "large", "keep_alive": 0}] * 3 and s.text().count("stays in memory") == 2, s.text()


def a_server_that_does_not_name_its_models(s):
    """It answers, but its answer does not say what is in its memory."""
    strange = [True]
    with model_server(s, lambda: None if strange[0] else [], []):
        p = s.start()
        s.until(lambda: "no clear answer" in s.text())
        time.sleep(3)
        assert s.count() == 0 and p.poll() is None, s.text()
        strange[0] = False
        assert p.wait(60) == 0 and s.count() == 8, s.text()


def an_agent_that_cannot_be_stopped(s):
    """As long as the agent that loads a model again and again is there, we do not start."""
    tools = s.dir / "bin"
    tools.mkdir()
    fake, there = tools / "launchctl", s.dir / "agent"
    there.write_text("")
    fake.write_text(f"#!/bin/sh\n[ $1 = print ] && [ -e {there} ] && echo running && exit 0\n[ $1 = print ] && exit 113\nexit 3\n")
    fake.chmod(0o755)
    s.env["PATH"] = f"{tools}{os.pathsep}{os.environ['PATH']}"
    p = s.start()
    s.until(lambda: "cannot stop no.such.agent" in s.text())
    time.sleep(3)
    assert s.count() == 0 and p.poll() is None, s.text()
    there.unlink()
    assert p.wait(60) == 0 and s.count() == 8, s.text()


def the_next_piece_of_work_waits_too(s):
    """The other project was seen by the piece of work before, which has ended. Its silence still counts from then."""
    s.other.write_text("")
    p = s.start()
    s.until(lambda: "waiting" in s.text())
    time.sleep(1)
    p.terminate()
    assert p.wait(30) == 130
    s.other.unlink()
    t0, q = time.time(), s.start()
    s.until(lambda: s.count() >= 1)
    assert time.time() - t0 >= 2.5, f"started {time.time() - t0:.1f} s after the last use, 4 s of silence are asked for"
    assert q.wait(60) == 0


def a_server_in_trouble(s):
    """It answers with an error, so nobody knows what is in its memory. When it is well again, we start."""
    status = [500]
    with model_server(s, list, [], lambda: status[0]):
        p = s.start()
        s.until(lambda: "does not answer" in s.text())
        time.sleep(3)
        assert s.count() == 0 and p.poll() is None, s.text()
        status[0] = 200
        assert p.wait(60) == 0 and s.count() == 8, s.text()


def somebody_comes_while_we_make_room(s):
    asked, came = [], []

    def models():
        if asked:
            return []
        if not came:
            s.use()                     # a request ends just while we ask for the first time
        came.append(time.time())
        return ["small"]
    with model_server(s, models, asked):
        p = s.start()
        s.until(lambda: s.count() >= 1)
        assert len(asked) == 1 and len(came) == 2 and came[1] - came[0] >= 3, f"nothing may be unloaded before 4 s of silence: {came}, {s.text()}"
        assert p.wait(60) == 0, s.text()


def tools_that_fail(s):
    """A tool that complains does not mean that nobody is there."""
    tools = s.dir / "bin"
    tools.mkdir()
    fake = tools / "lsof"
    fake.write_text("#!/bin/sh\necho 'lsof: cannot open the kernel' >&2\nexit 1\n")
    fake.chmod(0o755)
    s.env["PATH"] = f"{tools}{os.pathsep}{os.environ['PATH']}"
    p = s.start()
    s.until(lambda: "do not answer" in s.text())
    time.sleep(6)
    assert s.count() == 0 and p.poll() is None, s.text()
    fake.write_text("#!/bin/sh\nexit 1\n")             # nothing found, no complaint
    assert p.wait(60) == 0 and s.count() == 8, s.text()


def killed_before_the_child_is_known(s):
    """If we die between the start of the command and its entry in the lock, the command must not begin."""
    code = ("import os, sys; sys.path.insert(0, sys.argv[1])\nfrom slad import polite\n"
            "class Lock:\n def child(self, pid):\n  print(pid, flush=True)\n  os.kill(os.getpid(), 9)\n"
            "with polite.started(['/usr/bin/touch', sys.argv[2]], Lock()) as p:\n p.wait()")
    r = subprocess.run([sys.executable, "-c", code, str(SCRIPT.parent.parent), str(s.dir / "began")], capture_output=True, text=True, timeout=30)
    assert r.returncode == -9, r
    time.sleep(1)
    assert not (s.dir / "began").exists() and not running(int(r.stdout))


def no_log_means_taken(s):
    s.log.unlink()
    p = s.start()
    time.sleep(9)
    assert p.poll() is None and s.count() == 0 and "waiting" in s.text(), s.text()
    p.terminate()
    assert p.wait(30) == 130 and not s.lock.exists()


def open_connection_counts(s):
    """Port 22 of a machine we are logged in to from elsewhere has a connection from another computer. Linux shows it only to the administrator."""
    if "SSH_CONNECTION" not in os.environ or sys.platform != "darwin":
        return
    s.env["POLITE_PORTS"] = "22"
    p = s.start()
    time.sleep(9)
    assert s.count() == 0 and "in progress" in s.text(), s.text()
    p.terminate()
    p.wait(30)


CASES = (plain_run, error_code_is_passed_on, one_request_pauses, long_use_makes_us_leave, stopped_while_paused, a_second_signal_does_not_disturb_the_end, killed_run_takes_its_command_along,
         killed_while_paused, nothing_stays_behind, orphan_of_a_dead_run, a_killed_driver_takes_everything_along, a_killed_driver_stops_building,
         strangers_with_our_numbers, broken_lock, lock_of_a_living_run, lock_of_the_other_project, silence_counts_from_the_last_sign,
         the_next_piece_of_work_waits_too, a_model_that_stays_in_memory, a_server_that_does_not_name_its_models, an_agent_that_cannot_be_stopped, a_server_in_trouble, somebody_comes_while_we_make_room, tools_that_fail, killed_before_the_child_is_known,
         no_log_means_taken, open_connection_counts)


class Doubt(unittest.TestCase):
    """Whatever cannot be told counts against us."""

    def test_an_agent_is_gone_only_if_the_system_says_so(self):
        for code, gone in ((113, True), (0, False), (1, False), (3, False), (-9, False)):
            with self.subTest(code), mock.patch.object(polite.sys, "platform", "darwin"), \
                    mock.patch.object(polite.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, code, b"", b"Could not find service")):
                self.assertIs(polite.absent("gui/1/agent"), gone)
        for system, there, gone in (("darwin", "launchctl", False), ("darwin", None, False), ("linux", "launchctl", False), ("linux", None, True)):
            for error in (subprocess.TimeoutExpired("launchctl", 30), PermissionError(), FileNotFoundError()):
                with self.subTest(system, there=there, error=error), mock.patch.object(polite.sys, "platform", system), mock.patch.object(polite.shutil, "which", lambda _: there), \
                        mock.patch.object(polite.subprocess, "run", mock.Mock(side_effect=error)):
                    self.assertIs(polite.absent("gui/1/agent"), gone)

    def test_no_clear_list_of_models(self):
        with mock.patch.object(polite.time, "sleep"), mock.patch.object(polite, "say"):
            for answer, free in (('{"models": []}', True), ('{"models": {}}', False), ('{"models": ""}', False), ('{"models": null}', False), ('{"models": 0}', False), ("{}", False), ("[]", False),
                                 ("", False), ("null", False), ('{"models": [{}]}', False), ('{"models": ["a"]}', False)):
                with self.subTest(answer), mock.patch.object(polite.urllib.request, "urlopen", lambda *a, **k: io.StringIO(answer)):
                    self.assertIs(polite.unload(mock.Mock(busy=lambda silence: None), 9), free)

    def test_somebody_comes_while_models_are_unloaded(self):
        """We look again before every single model."""
        for signs, gone in (((None, None), ["a", "b"]), ((None, "a request"), ["a"]), (("a request",), [])):
            there, asked, busy = ["a", "b"], [], iter(signs)

            def server(request, timeout):
                if isinstance(request, str):
                    return io.StringIO(json.dumps({"models": [{"name": n} for n in there]}))
                there.remove(json.loads(request.data)["model"])
                return io.BytesIO(b"{}")
            with self.subTest(signs), mock.patch.object(polite, "say"), mock.patch.object(polite.urllib.request, "urlopen", server):
                self.assertIs(polite.unload(mock.Mock(busy=lambda silence: (asked.append(silence), next(busy))[1]), 180), gone == ["a", "b"])
                self.assertEqual((there, set(asked)), ([n for n in "ab" if n not in gone], {180}))


class Memory(unittest.TestCase):
    def test_every_sign_counts_until_it_is_old_enough(self):
        """The log knows only the requests to one server. Other signs are remembered here."""
        now, signs, log = [1000.0], {1010.0: "a request from another computer is in progress"}, [5000.0]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(polite, "LOCK", pathlib.Path(d) / "lock"), mock.patch.object(polite, "sign", lambda: signs.get(now[0])), \
                mock.patch.object(polite, "seconds_since_request", lambda: log[0]), mock.patch.object(polite.time, "time", lambda: now[0]):
            watch, seen = polite.Watch(), {}
            for t in (1000, 1010, 1019, 1041, 1189, 1190, 1300):
                now[0] = float(t)
                seen[t] = [bool(watch.busy(s)) for s in (9, 30, 180)]
            self.assertEqual(seen, {1000: [False] * 3, 1010: [True] * 3, 1019: [False, True, True], 1041: [False, False, True], 1189: [False, False, True],
                                    1190: [False] * 3, 1300: [False] * 3})
            now[0] = 1189.0             # the next piece of work knows what the one before it saw
            self.assertEqual([bool(polite.Watch().busy(s)) for s in (9, 30, 180)], [False, False, True])
            log[0] = 20.0
            self.assertEqual([bool(watch.busy(s)) for s in (9, 30, 180)], [False, True, True])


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
