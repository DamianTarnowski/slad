"""The engine for the reference machine (Apple silicon, MLX), for the trainings of E39:

    python slad/broad_read_arms.py --arm read-broad-a ARGUMENTS OF engine_mlx.py

This is slad/written_arms.py of E38 with another name of the arm, from which the names of the two files follow. Nothing else differs.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARMS = ("read-broad-a", "read-broad-b")


def main():
    sys.path[:0] = [str(HERE), str(HERE.parent)]
    import written_arms
    arm = sys.argv[sys.argv.index("--arm") + 1]
    if arm not in ARMS:
        raise SystemExit(f"this program trains only {' and '.join(ARMS)}")
    written_arms.ARM = arm
    written_arms.main()


if __name__ == "__main__":
    main()
