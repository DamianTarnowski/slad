"""Runs a program of this folder with a limit for the memory that MLX keeps for later use: python slad/less_memory.py GB slad/rescue.py ARGUMENTS...

Added on 24 December 2026, after E02 had stopped three times at the written facts. MLX keeps memory that is free again in case it is needed later, by default almost without a limit. With
64 long prompts at once 8.5 GB were in use and 13.9 GB were kept. Together that is more than the graphics part of the reference machine may hold (17.8 GB). The limit only says how much is
kept. It changes no calculation, no batch and no order.
"""
import runpy
import sys

import mlx.core as mx

if __name__ == "__main__":
    mx.set_cache_limit(int(float(sys.argv[1]) * 2**30))
    sys.argv = sys.argv[2:]
    runpy.run_path(sys.argv[0], run_name="__main__")
