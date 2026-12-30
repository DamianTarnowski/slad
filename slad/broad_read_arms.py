"""The engine for the reference machine (Apple silicon, MLX), for the trainings of E39:

    python slad/broad_read_arms.py --arm read-broad-a ARGUMENTS OF engine_mlx.py

This is slad/written_arms.py of E38 with another name of the arm, from which the names of the two files follow. Nothing else differs. After the training it writes training.json beside the record of the engine: the checksums of the programs that trained, of the two files and of the engine's record.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main():
    sys.path[:0] = [str(HERE), str(HERE.parent)]
    import written_arms
    from slad import broad_read as study, shared
    from slad.analyse import parse_lines
    of = lambda name: sys.argv[sys.argv.index(f"--{name}") + 1]
    arm, data, out, code = of("arm"), pathlib.Path(of("data")), pathlib.Path(of("out")), shared.code_id("mlx", *study.PROGRAMS)
    if arm not in study.ARMS:
        raise SystemExit(f"this program trains only {', '.join(study.ARMS)}")
    names = parse_lines(of("lines"))
    if some := [n for n in names if (out / n / "stat.json").exists()]:
        raise SystemExit(f"{arm}: there is a training already: {some}")
    files = {n: {f: shared.fingerprint(data / n / f) for f in study.files_of_arm(arm)} for n in names}
    written_arms.ARM = arm
    written_arms.main()
    for n in names:
        shared.write(out / n / study.RECORD, json.dumps({"arm": arm, "code": code, "files": files[n], "stat": shared.fingerprint(out / n / "stat.json")}, indent=1) + "\n")


if __name__ == "__main__":
    main()
