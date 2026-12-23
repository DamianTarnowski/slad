"""The engine of this machine: MLX on Apple silicon, PyTorch elsewhere."""
try:
    import mlx.core  # noqa: F401
    from engine_mlx import Engine, identity  # noqa: F401
    SCRIPT = "engine_mlx.py"
except ImportError:
    from engine_torch import Engine, identity  # noqa: F401
    SCRIPT = "engine_torch.py"
