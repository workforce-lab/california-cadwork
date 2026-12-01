"""Rebuild the RW3 wall forms in one command: the IFC, the checks, the figures and the design note.

Run from the root of the repository:

    python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py

It reads merced_sr99_lexo_ifc43_preliminary_r2.ifc as text (it never rewrites that file) and writes

    merced_sr99_lexo_ifc43_rw3_wall_forms.ifc
    rw3_wall_forms/README.md
    rw3_wall_forms/rw3_wall_forms_typical_section.png
    rw3_wall_forms/rw3_wall_forms_3d.png

Options:
    --repo DIR      root of the repository (default: the current folder)
    --work DIR      folder for the intermediate files; kept and reused, so a second run skips the
                    reading of the corridor file (default: a temporary folder, removed afterwards)
    --no-figures    skip the two figures, the slowest step
    --verbose       show the output of every step

The exit code is 0 only when every check passes: no clash, nothing inside the concrete, no broken
reference in the IFC, and every demand/capacity ratio at or under 1.00.
"""
import argparse, os, pickle, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "merced_sr99_lexo_ifc43_preliminary_r2.ifc"
OUT = "merced_sr99_lexo_ifc43_rw3_wall_forms.ifc"
IDS = ("7390", "8832", "384518")       # stem, footing and excavated ground of RW3 in SRC


def step(name, script, args, verbose):
    t = time.time()
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, script), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("%-34s %s  %.0f s" % (name, "ok" if r.returncode == 0 else "FAILED", time.time() - t))
    if verbose or r.returncode != 0:
        print(r.stdout.rstrip())
        print(r.stderr.rstrip())
    if r.returncode != 0:
        sys.exit(r.returncode)
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--work")
    ap.add_argument("--no-figures", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    src = os.path.join(repo, SRC)
    if not os.path.exists(src):
        sys.exit("Cannot find %s in %s. Run from the root of the repository, or pass --repo." % (SRC, repo))
    work = os.path.abspath(a.work) if a.work else tempfile.mkdtemp(prefix="rw3_wall_forms_")
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.join(repo, "rw3_wall_forms"), exist_ok=True)
    cache, elems, zones = (os.path.join(work, n) for n in ("CACHE.pkl", "ELEMENTS.pkl", "ZONES.pkl"))
    out = os.path.join(repo, OUT)
    fig = [os.path.join(repo, "rw3_wall_forms", n) for n in ("rw3_wall_forms_typical_section.png", "rw3_wall_forms_3d.png")]
    try:
        if os.path.exists(cache) and os.path.getmtime(cache) >= os.path.getmtime(src):
            print("%-34s %s" % ("read the corridor model", "reused " + cache))
        else:
            step("read the corridor model", "rw3_extract.py", [src, cache, *IDS], a.verbose)
        step("place the forms, write the IFC", "rw3_forms.py", [cache, out, elems], a.verbose)
        chk = step("check clashes and references", "rw3_check.py", [elems, out], a.verbose)
        if not a.no_figures:
            step("draw the figures", "rw3_draw.py", [elems, cache, *fig], a.verbose)
        step("stem heights along the wall", "rw3_zones.py", [cache, zones], a.verbose)
        step("write the design note", "rw3_report.py", [elems, zones, os.path.join(repo, "rw3_wall_forms", "README.md")], a.verbose)
        d = pickle.load(open(elems, "rb"))
    finally:
        if not a.work:
            shutil.rmtree(work, ignore_errors=True)
    rows = d["design"]["rows"]
    worst = max(rows, key=lambda r: r["r_p"])
    second = max((r for r in rows if r["r_l"] is not None), key=lambda r: r["r_l"])
    print()
    print("components in the IFC: %d" % len(d["el"]))
    for line in chk.splitlines():
        if line.startswith(("clashing pairs", "elements intruding", "IFC entities", "GlobalIds")):
            print(line)
    print("design pressure %.0f kPa (equation gives %.1f); pour up to %.2f m" % (d["design"]["p"], d["design"]["ccp_eq"], d["P"]["H_pour_max"]))
    print("largest demand/capacity ratio: %.2f (%s, %s; capacity from %s)" % (worst["r_p"], worst["group"], worst["item"], worst["basis"]))
    print("second check, older Caltrans stresses: %.2f (%s, %s)" % (second["r_l"], second["group"], second["item"]))
    over = [r for r in rows if r["r_p"] > 1.0 + 1e-9]
    if over:
        for r in over:
            print("OVER THE LIMIT: %s, %s: %.2f" % (r["group"], r["item"], r["r_p"]))
        sys.exit(1)
    print("every check passes; the design note is rw3_wall_forms/README.md")


if __name__ == "__main__":
    main()
