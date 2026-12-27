"""Bound retained unused MLX allocator storage to 0 GiB during E04 calibration and training.

Leaves slad/less_memory.py, slad/cache_lines.py, slad/cache_calibration.py and every tagged
source file untouched. Only changes the retained cache limit passed to less_memory.py from
2 GiB to 0 GiB to avoid retaining unused Metal cache and leave more headroom on the
reference machine (SmolLM2-1.7B-Instruct has 32 full KV heads). This does not bound active
tensor memory and may slow allocations. Calculations, batches, order, precision and checks
are unchanged.

    python slad/cache_zero.py calibrate MODEL CALIBRATION PYTHON [-u] slad/polite.py TRIES
    python slad/cache_zero.py run <run_lines.py arguments...>
"""
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slad import cache_calibration, cache_lines, e00b, run_lines  # noqa: E402

LIMIT = "0"


def bounded(program, *arguments):
    if Path(program) != run_lines.ROOT / "slad" / "engine_mlx.py":
        raise SystemExit("only the registered MLX engine can use this launcher")
    launcher = Path(program).with_name("less_memory.py")
    if hashlib.sha256(launcher.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != cache_lines.WRAPPER_SHA256:
        raise SystemExit("different allocator wrapper")
    return (launcher, LIMIT, program, *arguments)


def cal_arguments(program, *args):
    directory = e00b.ROOT / "slad"
    if Path(program) not in [directory / k for k in ("engine_mlx.py", "check.py", "wording.py")]:
        raise SystemExit("unrecognised job for the MLX calibration")
    wrapper, limit, _ = bounded(directory / "engine_mlx.py")
    return wrapper, limit, program, *args


class ZeroCalibration(e00b.Driver):
    def run(self, program, *args):
        execution = cal_arguments(program, *args)
        print(f"MLX unused cache limit 0 GiB for {Path(program).name}, less_memory.py {cache_lines.WRAPPER_SHA256}",
              flush=True)
        return super().run(*execution)


class ZeroDriver(run_lines.Driver):
    def run(self, program, *arguments):
        command = bounded(program, *arguments)
        print(f"MLX unused cache limit 0 GiB, less_memory.py {cache_lines.WRAPPER_SHA256}", flush=True)
        return super().run(*command)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("calibrate", "run"):
        raise SystemExit("usage: slad/cache_zero.py <calibrate|run> ...")
    mode = sys.argv[1]
    digest = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if mode == "calibrate":
        args = sys.argv[2:]
        if len(args) not in (5, 6) or e00b.ENGINE.name != "engine_mlx.py":
            raise SystemExit("usage on the reference machine: MODEL CALIBRATION PYTHON [-u] slad/polite.py TRIES")
        model, work = (Path(v).resolve() for v in args[:2])
        cache_calibration.guard(e00b.ROOT, work)
        cal_arguments(e00b.ENGINE)
        e00b.end_on_signals()
        driver = ZeroCalibration(model, work, args[2:])
        print("cache_zero.py", digest, flush=True)
        driver.out.mkdir(parents=True, exist_ok=True)
        with e00b.locked(driver.work, driver.out) as driver.lock:
            driver.main()
        return
    if run_lines.ENGINE.name != "engine_mlx.py":
        raise SystemExit("only the registered MLX engine can use this launcher")
    bounded(run_lines.ROOT / "slad" / "engine_mlx.py")
    run_lines.end_on_signals()
    print("cache_zero.py", digest, flush=True)
    old_argv = sys.argv
    original = run_lines.Driver
    try:
        sys.argv = [old_argv[0], *old_argv[2:]]
        run_lines.Driver = ZeroDriver
        run_lines.main()
    finally:
        run_lines.Driver = original
        sys.argv = old_argv


if __name__ == "__main__":
    main()
