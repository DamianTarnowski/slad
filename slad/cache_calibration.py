"""Bound only retained MLX allocator storage during the E04 calibration.

Use the same arguments as e00b.py, in a dedicated calibration copy called
repo-e04. That copy's wording.json is allowed to change. The three original
Python programs and their arguments are left intact.
"""
from pathlib import Path
import hashlib
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from slad import e00b,cache_lines  # noqa: E402


def arguments(program,*args):
    directory=e00b.ROOT/"slad"
    if Path(program) not in [directory/k for k in ("engine_mlx.py","check.py","wording.py")]:
        raise SystemExit("unrecognised job for the MLX calibration")
    wrapper,limit,_=cache_lines.bounded(directory/"engine_mlx.py")
    return wrapper,limit,program,*args


def guard(root,work):
    """The original calibration changes the wording file in its own tree."""
    if (root.name!="repo-e04" or (root/".git").exists() or root!=Path.cwd().resolve()
            or work!=root.parent/"e04/calibration" or not (root/"COMMIT").is_file()
            or not (root/"cards/E04-another-model.md").is_file()):
        raise SystemExit("use a separate E04 calibration copy and calibration output")


class Calibration(e00b.Driver):
    def run(self,program,*args):
        execution=arguments(program,*args)
        print(f"MLX unused cache limit 2 GiB for {Path(program).name}, less_memory.py {cache_lines.WRAPPER_SHA256}",
              flush=True)
        return super().run(*execution)


def main():
    if len(sys.argv) not in (6,7) or e00b.ENGINE.name!="engine_mlx.py":
        raise SystemExit("usage on the reference machine: MODEL CALIBRATION PYTHON [-u] slad/polite.py TRIES")
    model,work=(Path(v).resolve() for v in sys.argv[1:3])
    guard(e00b.ROOT,work)
    arguments(e00b.ENGINE)
    e00b.end_on_signals()
    driver=Calibration(model,work,sys.argv[3:])
    print("cache_calibration.py",hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),flush=True)
    driver.out.mkdir(parents=True,exist_ok=True)
    with e00b.locked(driver.work,driver.out) as driver.lock:
        driver.main()


if __name__=="__main__":
    main()
