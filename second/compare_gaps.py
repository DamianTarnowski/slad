"""E20: lays the output of slad/gaps.py beside that of second/gaps.py.

    python -m second.compare_gaps usual OUT USUAL [without=SIZE,SIZE]        the usual tests of all ways, new and older ones, into USUAL/SIZE/WAY/line-001/answers.jsonl, where the second program wants them
    python -m second.compare_gaps results/E20/gaps.json results/E20/second.json

Compared is the block "for comparison" of the first file with the whole second file: the eleven claims with their lines, intervals, verdicts, recalls and recounts, all shares with their intervals, and the usual tests. Every entry must be there in both. A number that differs is printed, and the program ends with code 1.
Not in the second file, and so not compared: the comparison with E17, the blind reading, the trained tokens, and the differences of two arms outside the claims.
"""
import json
import pathlib
import sys
import tarfile

from .compare_orders import compare

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINES, FEW = tuple(range(1, 13)), (1, 5, 9)
OLDER = {"1.5B": {"plain": ("E05/1.5B", "fixed"), "mix": ("E05/1.5B", "mix"), "many": ("E17", "guard-many")}, "3B": {"plain": ("E05/3B", "fixed"), "mix": ("E05/3B", "mix"), "prompts": ("E17", "fixed-many")}, "7B": {"plain": ("E05/7B", "fixed"), "mix": ("E05/7B", "mix")}}
NEW = {"1.5B": {"gaps": "gaps", "phrase": "phrase"}, "3B": {"many": "guard-many", "gaps": "gaps"}, "7B": {"many": "guard-many", "gaps": "gaps"}}


def usual(out, target, without=()):
    """Copies the answers after 648 steps, for the untrained model those before the first step of arm fixed."""
    def put(size, way, line, raw):
        path = target / size / way / line / "answers.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    count = 0
    for size in (s for s in OLDER if s not in without):
        wanted = {}
        for way, (archive, arm) in {**OLDER[size], "untrained": (f"E05/{size}", "fixed")}.items():
            for n in FEW if way in ("mix", "untrained") else LINES:
                wanted[archive, f"runs/{arm}/line-{n:03d}/answers-{0 if way == 'untrained' else 648}.jsonl"] = way, f"line-{n:03d}"
        for archive in dict.fromkeys(a for a, _ in wanted):
            with tarfile.open(ROOT / "results" / archive / "raw.tar.xz") as tar:
                for m in tar:
                    if goal := wanted.pop((archive, m.name.removeprefix("./")), None):
                        put(size, *goal, tar.extractfile(m).read())
                        count += 1
        if wanted:
            raise SystemExit(f"not in the archives: {', '.join('/'.join(k) for k in wanted)}")
        for way, arm in NEW[size].items():
            for n in LINES:
                put(size, way, f"line-{n:03d}", (out / "runs" / size / arm / f"line-{n:03d}" / "answers-648.jsonl").read_bytes())
                count += 1
    return count


def main():
    if sys.argv[1] == "usual":
        without = [s for x in sys.argv[4:] if x.startswith("without=") for s in x[8:].split(",")]
        print(usual(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), without), "files")
        return
    count, out = compare(*(json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3]))
    print(*out[:200], f"{count} sentences and numbers compared, {len(out)} different", sep="\n")
    sys.exit(bool(out) or not count)


if __name__ == "__main__":
    main()
