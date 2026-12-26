"""Run the unmodified line driver with a bounded MLX allocator cache in each engine process.

Same arguments as slad/run_lines.py. Use only on the reference machine.
The earlier wrapper in less_memory.py limits retained, unused memory to 2 GiB.
"""
import hashlib
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from slad import run_lines  # noqa: E402


WRAPPER_SHA256="d1adbd44c4318ea8837d6e5e33b6241e9c656d6f7e9b12e3cf678967a496c21f"


def bounded(program,*arguments):
    if Path(program)!=run_lines.ROOT/"slad"/"engine_mlx.py":
        raise SystemExit("only the registered MLX engine can use this launcher")
    launcher=Path(program).with_name("less_memory.py")
    if hashlib.sha256(launcher.read_bytes().replace(b"\r\n",b"\n")).hexdigest()!=WRAPPER_SHA256:
        raise SystemExit("different allocator wrapper")
    return (launcher,"2",program,*arguments)


class LimitedDriver(run_lines.Driver):
    def run(self,program,*arguments):
        # The original Driver validates the Python and polite prefix and owns
        # the locks, the child watchdog, and all checks of the training.
        command=bounded(program,*arguments)
        print(f"MLX unused cache limit 2 GiB, less_memory.py {WRAPPER_SHA256}",flush=True)
        return super().run(*command)


def main():
    run_lines.end_on_signals()
    original=run_lines.Driver
    try:
        run_lines.Driver=LimitedDriver
        run_lines.main()
    finally:
        run_lines.Driver=original


if __name__=="__main__":
    main()
