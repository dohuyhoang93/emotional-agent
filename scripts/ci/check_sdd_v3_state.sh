#!/usr/bin/env bash
# =============================================================================
# CI SDD v3.1.1 State & Gate Integrity Check: check_sdd_v3_state.sh
# Enforces SDD v3 §1.8, §2.2, §14, §18 on PROJECT_STATE.yaml and APR-*.yaml.
# Usage:
#   bash scripts/ci/check_sdd_v3_state.sh
#   bash scripts/ci/check_sdd_v3_state.sh --self-test
# =============================================================================
set -euo pipefail

RUN_SELF_TEST=0
STATE_FILE="${1:-PROJECT_STATE.yaml}"
REPO_ROOT="."

if [ "${1:-}" = "--self-test" ]; then
  RUN_SELF_TEST=1
  STATE_FILE="PROJECT_STATE.yaml"
elif [ -n "${2:-}" ]; then
  REPO_ROOT="$2"
fi

check_state_file() {
  local target_state="$1"
  local root_dir="$2"

  python3 - "$target_state" "$root_dir" <<'PY'
import hashlib
import os
import re
import sys

state_path, root_dir = sys.argv[1], sys.argv[2]
if not os.path.isfile(state_path):
    print(f"FAIL: State file not found: {state_path}")
    sys.exit(1)

with open(state_path, "r", encoding="utf-8") as f:
    content = f.read()

def extract_scalar(block_name, key):
    pattern = rf"(?ms)^{re.escape(block_name)}:\s*\n((?:[ \t]+.*\n?)*)"
    m = re.search(pattern, content)
    if not m:
        return None
    block = m.group(1)
    km = re.search(rf"(?m)^[ \t]+{re.escape(key)}:\s*(.+)$", block)
    if not km:
        return None
    val = km.group(1).strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    if val in ("null", "~", ""):
        return None
    return val

errors = []

guide_ver = extract_scalar("project", "guide_version")
if guide_ver not in ("3.1.0", "3.1.1"):
    errors.append(f"project.guide_version must be '3.1.1' (or legacy '3.1.0'), got {guide_ver!r}")

qgp_profile = extract_scalar("project", "qgp_profile")
if not qgp_profile:
    errors.append("project.qgp_profile is missing")

cycle_status = extract_scalar("cycle", "status")
current_proc = extract_scalar("cycle", "current_process")
proc_status = extract_scalar("cycle", "process_status")

if not current_proc:
    errors.append("cycle.current_process is missing")
if not proc_status:
    errors.append("cycle.process_status is missing")

# Check at most 1 in_progress process field in cycle block
in_prog_matches = re.findall(r"(?m)^\s+process_status:\s*in_progress\b", content)
if len(in_prog_matches) > 1:
    errors.append(f"Multiple in_progress process_status entries found ({len(in_prog_matches)})")

ocap_status = extract_scalar("ocap", "status")
feedback_status = extract_scalar("feedback", "status")
if ocap_status == "blocked" and proc_status == "in_progress":
    errors.append("ocap.status is blocked while cycle.process_status is in_progress")
if feedback_status == "blocked" and proc_status == "in_progress":
    errors.append("feedback.status is blocked while cycle.process_status is in_progress")

# If implementing (P22+) in an active cycle, require approved G7 APR and verify artifact sha256 if declared
if cycle_status == "in_progress" and current_proc and any(
    current_proc.startswith(p) for p in ("P22-", "P23-", "P24-", "P25-", "P26-")
):
    apr_status = extract_scalar("approval", "status")
    apr_id = extract_scalar("approval", "apr_id")
    if apr_status != "approved" or not apr_id:
        errors.append(f"Active process {current_proc} requires approved APR in PROJECT_STATE.yaml")
    else:
        apr_path = os.path.join(root_dir, "Documents", "Approvals", f"{apr_id}.yaml")
        if not os.path.isfile(apr_path):
            errors.append(f"APR file not found: {apr_path}")
        else:
            with open(apr_path, "r", encoding="utf-8") as af:
                apr_text = af.read()
            if not re.search(r"(?m)^gate_id:\s*G7\b", apr_text):
                errors.append(f"APR {apr_id} must declare gate_id: G7 for SDD v3.1 execution")
            # Verify sha256 entries paired with path: if present
            for path_m in re.finditer(r"(?m)^\s+path:\s*[\"']?([^\"'\n]+)[\"']?\s*\n\s+sha256:\s*[\"']?([a-fA-F0-9]{64})[\"']?", apr_text):
                rel_p, expected_sha = path_m.group(1).strip(), path_m.group(2).lower()
                full_p = os.path.join(root_dir, rel_p)
                if not os.path.isfile(full_p):
                    errors.append(f"APR baseline artifact missing: {rel_p}")
                else:
                    h = hashlib.sha256()
                    with open(full_p, "rb") as bf:
                        for chunk in iter(lambda: bf.read(1024 * 1024), b""):
                            h.update(chunk)
                    actual_sha = h.hexdigest().lower()
                    if actual_sha != expected_sha:
                        errors.append(f"SHA256 mismatch for {rel_p}: expected {expected_sha}, got {actual_sha}")

if errors:
    for e in errors:
        print(f"FAIL: {e}")
    sys.exit(1)

print(f"[CI-SDDv3-STATE] PASSED: {state_path} (guide={guide_ver}, proc={current_proc}, status={proc_status})")
PY
}

if [ "$RUN_SELF_TEST" = "1" ]; then
  echo "[CI-SDDv3-STATE] Running check on workspace $STATE_FILE..."
  check_state_file "$STATE_FILE" "$REPO_ROOT"

  TMP_DIR=$(mktemp -d)
  trap 'rm -rf "$TMP_DIR"' EXIT

  cat > "$TMP_DIR/bad_state.yaml" <<'EOF'
project:
  id: EMOTIONAL-AGENT
  guide_version: "3.1.1"
  qgp_profile: "Governance/QGP/PROFILES/emotional-agent.yaml"
cycle:
  id: SDD-TEST
  status: in_progress
  current_process: P22-IMPLEMENT
  process_status: in_progress
approval:
  status: pending
  apr_id: null
ocap:
  status: blocked
feedback:
  status: clear
EOF

  if check_state_file "$TMP_DIR/bad_state.yaml" "$TMP_DIR" >/dev/null 2>&1; then
    echo "[CI-SDDv3-STATE] SELF-TEST FAILED: invalid P22 without APR / blocked OCAP was NOT caught!"
    exit 1
  fi
  echo "[CI-SDDv3-STATE] SELF-TEST PASSED: invalid state & missing G7 APR blocked."
else
  check_state_file "$STATE_FILE" "$REPO_ROOT"
fi
