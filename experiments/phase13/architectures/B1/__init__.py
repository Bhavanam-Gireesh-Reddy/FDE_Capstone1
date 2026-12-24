"""Offline B1 adapter over the pinned B0 notebook runtime."""
from pathlib import Path
from .. import runtime as historical

HERE = Path(__file__).resolve().parent


def runtime(arm="B1"):
    if arm != "B1":
        return historical(arm)
    ns = historical("B0")
    ns.update(_baseline_verify=ns["verify"], _render=ns["_agent_grounded_candidate"],
              _baseline_consent=ns["_agent_cancel_authorization"])
    for unit in ("controller.py", "resolution.py"):
        path = HERE / unit
        exec(compile(path.read_bytes(), str(path), "exec"), ns)
    return ns
