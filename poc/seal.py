import hashlib, json, os, re, subprocess
from pathlib import Path

e = os.environ
assert e["CENTER_REPO"] == "deer-flow/merge-queue-playground"
assert re.fullmatch(r"[0-9a-f]{40}", e["CENTER_SHA"])
assert subprocess.check_output(["git", "-C", "shared", "rev-parse", "HEAD"], text=True).strip() == e["CENTER_SHA"]
assert subprocess.check_output(["git", "-C", "candidate", "rev-parse", "HEAD"], text=True).strip() == e["CALLER_SHA"]
data = Path("candidate/poc/candidate.json").read_bytes()
fixture = json.loads(data)
assert fixture == {"api": "0.2.9", "minimum_api": "0.2.10", "required": False}
policy = json.loads(Path("shared/poc/policy.json").read_text())
assert policy["optional_mismatch"] in {"advisory_failed", "not_applicable"}
receipt = {
    "schema_version": 1, "center_repo": e["CENTER_REPO"], "center_sha": e["CENTER_SHA"], "center_ref": e["CENTER_REF"],
    "caller_sha": e["CALLER_SHA"], "candidate_sha256": hashlib.sha256(data).hexdigest(),
    "attempt": int(e["ATTEMPT"]), "optional_mismatch": policy["optional_mismatch"],
    "publish": False,
}
Path("channel-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
with open(e["GITHUB_OUTPUT"], "a") as out:
    out.write("center_sha=" + e["CENTER_SHA"] + "\n")
with open(e["GITHUB_STEP_SUMMARY"], "a") as out:
    out.write("Synthetic receipt (no publication):\n\n```json\n" + json.dumps(receipt, indent=2) + "\n```\n")
print(json.dumps(receipt))
