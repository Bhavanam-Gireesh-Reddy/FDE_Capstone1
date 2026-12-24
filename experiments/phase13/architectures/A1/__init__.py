"""Offline A1 adapter. Extend the verified A0 namespace with two local source units."""
from pathlib import Path
from .. import runtime as historical

HERE = Path(__file__).resolve().parent


def install(ns):
    for name in ("controller.py", "verifier.py"):
        source = (HERE / name).read_bytes()
        exec(compile(source, str(HERE / name), "exec"), ns)
    return ns


def runtime(arm="A1"):
    if arm != "A1":
        return historical(arm)
    return install(historical("A0"))
