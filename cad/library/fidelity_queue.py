"""Run check_fidelity.py's comparison in several processes at once (PR 70, ping G re-ran the issue 48 gates with it).

check_fidelity.py --all-cached runs every part in one process and writes its JSON only at the end: 113 parts took
about 90 s each on the loaded 4-CPU runner, so about 2.7 h, with nothing saved until the last part. Here every worker
reads the same list of refs, claims each ref by creating a file in a shared folder (O_EXCL, so two workers never take
the same part), and rewrites its own JSON after every part. Workers can be added while others run; a killed worker
loses only the part it was on (delete that part's claim file and start a worker to redo it). Same gates and options as
`check_fidelity.py --all-cached --with-default`; the JSON rows are the same, so vendor_table.py reads them as is.

    python -c "import sys; sys.path.insert(0, 'cad/library'); import check_fidelity as C; print(*C.cached_refs(), sep=chr(10))" > /tmp/refs.txt
    mkdir -p /tmp/claims
    python cad/library/fidelity_queue.py . /tmp/claims /tmp/fid1.json /tmp/refs.txt &   # one per free CPU
    python cad/library/fidelity_queue.py . /tmp/claims /tmp/fid2.json /tmp/refs.txt &
    python design/integrated/fidelity/vendor_table.py /tmp/fid1.json /tmp/fid2.json --before design/integrated/fidelity/before_issue48.json

Needs the private vendor cache (cad/vendor-cache/), as check_fidelity.py does. Keep the JSON files out of git, as
check_fidelity.py's are (they are read off the makers' files); commit the table vendor_table.py writes.
"""
import json
import os
import sys
import time
from pathlib import Path


def main() -> int:
    root, claim, outj, refs_file = (Path(a).resolve() for a in sys.argv[1:5])
    os.chdir(root)
    sys.path.insert(0, str(root / "cad" / "library"))
    import check_fidelity as C  # noqa: E402
    keys = ("mating_d_mm", "mating_pos_mm", "mating_axis_deg", "env_mm", "env_pct", "surf_mating_mm", "surf_other_mm",
            "vol_pct")
    gates = {k: C.F.GATES[k] for k in keys}
    refs = [ln.strip() for ln in refs_file.read_text().splitlines() if ln.strip()]
    rows = json.loads(outj.read_text()) if outj.exists() else []
    for ref in refs:
        try:
            fd = os.open(claim / ref.replace("/", "__"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
        except FileExistsError:
            continue
        t0 = time.time()
        try:
            r = C.compare(ref, gates, True, False, surface=True)
        except Exception as e:  # noqa: BLE001
            r = dict(ref=ref, pn=ref, vendor="", status=f"error: {type(e).__name__}: {e}"[:200])
        rows.append(r)
        outj.write_text(json.dumps(rows, indent=1, default=str))
        print(f"{r['status']:<10} {ref} ({time.time() - t0:.0f} s)", flush=True)
    print("WORKER DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
