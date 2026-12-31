#!/usr/bin/env python3
"""Only allowlisted public, merged upstream changes; no arbitrary PR code inputs."""
import argparse
import json
import os
import subprocess
from pathlib import Path

UPSTREAM = "https://github.com/bytedance/deer-flow.git"
BASE = "8b4903f113b6bc13946ac71c524939c526313b4d"
BEFORE = "3a38f85015e094ac3a674385208929d5f0a97c30"
FIXED = "288f311ed710fc68ca91f5f7945a3ed4d93c4895"
PATCHES = {
    "10-real-9445": (BASE, "f688881ab9e38eaaacfae133aeb3ffe743fc0441"),
    "20-real-9642": ("f688881ab9e38eaaacfae133aeb3ffe743fc0441", "613e89cc879c1031dcee21a640696e93cf4141ab"),
}
SYNTHETIC = {"30-budget-a", "40-budget-b"}
SNAPSHOTS = {"90-9839-before": BEFORE, "91-9839-fixed": FIXED}
GUIDANCE = Path("backend/app/channels/AGENTS.md")
ALLOWED = set(PATCHES) | SYNTHETIC | set(SNAPSHOTS)


def run(*args, cwd=None, data=None):
    return subprocess.run(args, cwd=cwd, input=data, check=True, stdout=subprocess.PIPE).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", required=True, type=Path)
    ap.add_argument("--evidence", required=True, type=Path)
    ap.add_argument("--local-mirror", help="local verification only")
    a = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    head = run("git", "rev-parse", "HEAD", cwd=root).decode().strip()
    if os.getenv("GITHUB_SHA") and os.environ["GITHUB_SHA"] != head:
        raise SystemExit("candidate checkout does not match event SHA")
    case_files = sorted(p for p in (root / "cases").iterdir() if p.name != ".keep")
    cases = [p.name for p in case_files]
    if set(cases) - ALLOWED or any(p.is_symlink() or not p.is_file() or p.read_bytes() != b"enabled\n" for p in case_files):
        raise SystemExit("unrecognized experiment input")
    snapshots = set(cases) & set(SNAPSHOTS)
    if snapshots and len(cases) != 1:
        raise SystemExit("historical snapshot cannot be combined")
    base = SNAPSHOTS[cases[0]] if snapshots else BASE
    h = a.history.resolve()
    ev = a.evidence.resolve()
    h.mkdir()
    ev.mkdir(parents=True, exist_ok=True)
    run("git","init","-q","-b","history",cwd=h)
    run("git","remote","add","origin",a.local_mirror or UPSTREAM,cwd=h)
    shas = {base}
    for case in cases:
        if case in PATCHES:
            shas.update(PATCHES[case])
    run("git","-c","credential.helper=","fetch","--no-tags","--depth=1","origin",*sorted(shas),cwd=h)
    run("git","checkout","--detach",base,cwd=h)
    original_tree = run("git","rev-parse",f"{base}^{{tree}}",cwd=h).decode().strip()
    for case in cases:
        if case in PATCHES:
            parent, merged = PATCHES[case]
            commit = run("git","cat-file","-p",merged,cwd=h).decode().splitlines()
            if [x[7:] for x in commit if x.startswith("parent ")] != [parent]:
                raise SystemExit("source commit parent mismatch")
            patch = run("git","diff","--binary",parent,merged,cwd=h)
            run("git","apply","--check","--index","-",cwd=h,data=patch)
            run("git","apply","--index","-",cwd=h,data=patch)
        elif case in SYNTHETIC:
            f = h / GUIDANCE
            data = f.read_bytes()
            # Benign, independent comment additions of 40+ bytes at different
            # locations in an actual near-budget guidance document.
            marker = ("<!-- isolated budget replay fixture " + case[-1] + " -->\n").encode()
            if case == "30-budget-a":
                newline = data.index(b"\n")+1
                data = data[:newline]+marker+data[newline:]
            else:
                data += marker
            f.write_bytes(data)
            run("git","add","--",str(GUIDANCE),cwd=h)
    tree = run("git","write-tree",cwd=h).decode().strip()
    # The real consecutive pair must reconstruct the exact historical tree.
    if cases == list(PATCHES):
        expected = run("git","rev-parse",PATCHES[cases[-1]][1]+"^{tree}",cwd=h).decode().strip()
        if tree != expected:
            raise SystemExit("combined tree differs from actual upstream history")
    if tree != original_tree:
        env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-31T00:00:00Z", GIT_COMMITTER_DATE="2026-12-31T00:00:00Z")
        subprocess.run(["git","-c","user.name=Replay experiment","-c","user.email=replay@example.invalid","commit","-qm","Materialized pinned public changes"],cwd=h,env=env,check=True)
    if run("git","status","--porcelain",cwd=h):
        raise SystemExit("materialized history dirty")
    evidence = {
        "candidate_sha": head,
        "event": os.getenv("GITHUB_EVENT_NAME", "local"),
        "run_id": os.getenv("GITHUB_RUN_ID"),
        "run_attempt": os.getenv("GITHUB_RUN_ATTEMPT"),
        "upstream_base": base,
        "source_tree": tree,
        "cases": cases,
        "patches": [PATCHES[c] for c in cases if c in PATCHES],
        "budget_bytes": len((h/GUIDANCE).read_bytes()),
    }
    (ev/"provenance.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print(json.dumps(evidence))
if __name__ == "__main__":
    main()
