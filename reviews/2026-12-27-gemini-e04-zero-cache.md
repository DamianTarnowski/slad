# E04. Zero retained MLX cache limit after Metal OOM

27 December 2026. An independent read-only instance of Gemini 4 Neon (High) reviewed `slad/cache_zero.py`, `tests/test_cache_zero.py`, and the private stage-script change calling `cache_zero.py` alongside `slad/less_memory.py`, `slad/cache_lines.py`, `slad/cache_calibration.py`, `slad/e00b.py`, and `slad/run_lines.py`. No decoded SmolLM2 answers were opened or available, and no shared machines were touched. The lead (Gemini 4 Neon (High)) verified every remark against the files before answering.

1. **[Critical] Existing `repo-e04` snapshot would abort resume in `e04_files.py`.** `same_sources` hashes every file under `slad/`, `cards/`, `second/`, and `data/`.
   - **Accepted.** Before resuming `e04-calibrate`, preserve/rename the existing `repo-e04` to `repo-e04-2gib` (no deletion) so `e04_files.py` creates a fresh `repo-e04` from the newly synced snapshot containing `slad/cache_zero.py`.

2. **[Moderate] `mx.set_cache_limit(0)` does not bound active tensor memory and may slow allocations.**
   - **Accepted.** Softened the `slad/cache_zero.py` docstring to state that it leaves more headroom rather than guaranteeing no OOM, does not bound active tensor memory, and may slow allocations. Treating the rerun of `lr-5e-05`, `line-101` as an empirical check.

3. **[Moderate] Mixed allocator limits mid-calibration must be recorded (Constitution 3.1).**
   - **Accepted.** Recording explicitly in `JOURNAL.md` (and later E04 remarks) that `wording`, `base-01`, `lr-0.0001` (lines 101 and 102), and `checked.json` completed under `2 GiB`, while `lr-5e-05` onward and the main E04 run use `0 GiB`. No calculation, batch, order, precision, or registered rule changed, and no decoded answers were read before switching.

4. **[Moderate] Private `e04_files.py` omitted `cache_zero.py` digest.**
   - **Accepted.** Added `print("cache_zero.py", digest(repo/"slad/cache_zero.py"), flush=True)` to the private launcher.

5. **[Moderate] `tests/test_cache_zero.py` omitted `main()`, `Driver.run()` forwarding, and wrapper-hash mismatch.**
   - **Accepted.** Added unit tests covering `ZeroDriver.run()` / `ZeroCalibration.run()` forwarding, `main()` dispatch and `run_lines.Driver`/`sys.argv` restoration, and `less_memory.py` SHA-256 mismatch rejection (11/11 tests passing across `test_cache_zero`, `test_cache_calibration`, and `test_cache_lines`).

6. **[Minor] `run` mode engine check, early signal setup, and `sys.argv` restoration.**
   - **Accepted.** Added `run_lines.ENGINE.name != "engine_mlx.py"` guard, moved `run_lines.end_on_signals()` before dispatch, and restored `sys.argv` in `finally:`.

7. **[Minor] Platform-independent self-digest and inherited `STOP:` naming.**
   - **Accepted.** Normalized `\r\n -> \n` when computing `cache_zero.py`'s self-digest (`6ae43e42792ccd7be6627bb877ccd366f601925407df7ad39c25d7345768cea6`). Kept `STOP: less_memory.py ended with code ...` for consistency with `cache_lines.py` and `cache_calibration.py`.

8. **[Minor] `receive_snapshot.py` `known` regex omits `cache_zero`.**
   - **Postponed.** Invocations via `slad/cache_zero.py` already match the `slad/[A-Za-z0-9_-]+[.](?:py|sh)` branch; optional cleanup later.
