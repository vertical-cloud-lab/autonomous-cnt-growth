"""Small helpers that write OpenFOAM 14 (openfoam.org) case files from Python dictionaries, so every case in
simulation/cfd/ is generated from a script and committed as text."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

FOAM_BASHRC = "/opt/openfoam14/etc/bashrc"
HEADER = """FoamFile
{{
    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
"""


def fmt(v, ind=0) -> str:
    sp = "    " * ind
    if isinstance(v, dict):
        out = []
        for k, x in v.items():
            if isinstance(x, dict):
                out.append(f"{sp}{k}\n{sp}{{\n{fmt(x, ind + 1)}{sp}}}\n")
            elif x is None:
                out.append(f"{sp}{k};\n")
            elif isinstance(x, Raw):
                out.append(f"{sp}{k} {x.s};\n")
            else:
                out.append(f"{sp}{k} {val(x)};\n")
        return "".join(out)
    raise TypeError(v)


class Raw:
    """Text written verbatim after the key."""

    def __init__(self, s: str):
        self.s = s


def val(x) -> str:
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return f"{x:.10g}"
    if isinstance(x, (list, tuple)):
        return "(" + " ".join(val(y) for y in x) + ")"
    return str(x)


def write(case: Path, rel: str, body, cls: str = "dictionary", extra: str = "") -> None:
    p = Path(case) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    loc = str(Path(rel).parent)
    obj = Path(rel).name
    text = HEADER.format(cls=cls, loc=loc, obj=obj) + "\n"
    text += body if isinstance(body, str) else fmt(body)
    text += extra
    p.write_text(text)


def field(case: Path, rel: str, cls: str, dims: str, internal: str, bfs: dict) -> None:
    body = f"dimensions      {dims};\n\ninternalField   {internal};\n\nboundaryField\n{{\n"
    for name, d in bfs.items():
        body += f"    {name}\n    {{\n"
        for k, v in d.items():
            body += f"        {k} {v if isinstance(v, str) else val(v)};\n"
        body += "    }\n"
    body += "}\n"
    write(case, rel, body, cls=cls)


def run(case: Path, cmd: str, log: str | None = None, timeout: int | None = None) -> subprocess.CompletedProcess:
    """Run an OpenFOAM command in the case with the environment sourced; output to log.<name>."""
    name = log or cmd.split()[0]
    full = f"source {FOAM_BASHRC} && cd '{case}' && {cmd} > log.{name} 2>&1"
    r = subprocess.run(["bash", "-c", full], timeout=timeout)
    if r.returncode != 0:
        tail = (Path(case) / f"log.{name}").read_text()[-3000:]
        raise RuntimeError(f"{cmd} failed in {case}:\n{tail}")
    return r


def latest_time(case: Path) -> str:
    ts = []
    for d in Path(case).iterdir():
        if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name):
            try:
                ts.append((float(d.name), d.name))
            except ValueError:
                pass
    return max(ts)[1] if ts else "0"


def read_internal_scalar(path: Path):
    """Internal field values of a volScalarField written in ascii (uniform or nonuniform)."""
    import numpy as np
    s = Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", s)
    if m:
        n = int(m.group(1))
        start = m.end()
        end = s.index(")", start)
        return np.array(s[start:end].split(), dtype=float)[:n]
    m = re.search(r"internalField\s+uniform\s+([-0-9.eE+]+)", s)
    return float(m.group(1)) if m else None


def read_internal_vector(path: Path):
    import numpy as np
    s = Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", s)
    n = int(m.group(1))
    body = s[m.end():]
    vals = re.findall(r"\(([-0-9.eE+]+) ([-0-9.eE+]+) ([-0-9.eE+]+)\)", body[: body.index("\n)\n")])
    return np.array(vals[:n], dtype=float)


def read_patch_vector_centres(path: Path, patch: str):
    """Boundary face centres of a patch from a C field written by postProcess -func writeCellCentres."""
    import numpy as np
    s = Path(path).read_text()
    i = s.index("boundaryField")
    j = s.index(f"\n    {patch}\n", i)
    blk = s[j: s.index("\n    }\n", j)]
    m = re.search(r"value\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", blk)
    if not m:
        m2 = re.search(r"value\s+uniform\s+\(([-0-9.eE+ ]+)\)", blk)
        return np.array([m2.group(1).split()], dtype=float)
    vals = re.findall(r"\(([-0-9.eE+]+) ([-0-9.eE+]+) ([-0-9.eE+]+)\)", blk[m.end():])
    return np.array(vals[: int(m.group(1))], dtype=float)


def nonuniform_vector(vs) -> str:
    return "nonuniform List<vector> " + str(len(vs)) + "\n(\n" + "\n".join(
        f"({a:.8g} {b:.8g} {c:.8g})" for a, b, c in vs) + "\n)"


def nonuniform_scalar(vs) -> str:
    return "nonuniform List<scalar> " + str(len(vs)) + "\n(\n" + "\n".join(f"{a:.8g}" for a in vs) + "\n)"


def ncpu() -> int:
    return os.cpu_count() or 1
