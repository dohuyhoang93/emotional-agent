#!/usr/bin/env bash
# =============================================================================
# check_process_standards.sh — SDD v3.1.1 Process Standard & Input Binding Check
# Schema: PROCESS_STANDARD_STRUCTURED/2.0.0 (Markdown tables parsed to YAML).
# Verifies:
#   - All 26 Process/P*/PROCESS_STANDARD.yaml exist and parse as YAML
#   - schema_version 2.0.0 + artifact_type PROCESS_STANDARD
#   - Control/Purpose/Preconditions/Scope fields exist
#   - P1-P4 parameters are arrays of structured items (id/severity + rule fields)
#   - Activity 0 (Instantiate & Freeze) is present and first
#   - No Markdown table syntax remains in any standard
#   - No .md files exist under Process/ (FMT-PROCESS-YAML)
#   - HANDOFF.yaml exists and HANDOFF.md is absent
#   - §13 input binding / counter / feedback / living-standard are structured
#   - Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml covers all 26 processes
#   - PROJECT_STATE.yaml has counter/feedback/living-standard schemas and agent_may_reset: false
#   - Migration manifest covers every standard; structured coverage PASS + sha256 match
# Usage:
#   bash scripts/ci/check_process_standards.sh [repo_root]
#   bash scripts/ci/check_process_standards.sh --self-test
# =============================================================================
set -euo pipefail

REPO_ROOT="."
RUN_SELF_TEST=0

if [ "${1:-}" = "--self-test" ]; then
  RUN_SELF_TEST=1
elif [ -n "${1:-}" ]; then
  REPO_ROOT="$1"
fi

check_all() {
  local root="$1"
  python3 - "$root" <<'PY'
import glob
import hashlib
import os
import re
import sys

try:
    import yaml
except ImportError:
    print("FAIL: PyYAML not available; cannot validate YAML artifacts")
    sys.exit(1)

root = sys.argv[1]
errors = []


def flatten(value, out):
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for v in value.values():
            flatten(v, out)
    elif isinstance(value, list):
        for v in value:
            flatten(v, out)
    return out


def text_of(standard):
    return "\n".join(flatten(standard, []))


std_paths = sorted(glob.glob(os.path.join(root, "Process", "P*", "PROCESS_STANDARD.yaml")))
if len(std_paths) != 26:
    errors.append(f"Expected 26 PROCESS_STANDARD.yaml files, found {len(std_paths)}")

# FMT-PROCESS-YAML: no Markdown under Process/** at all.
md_paths = glob.glob(os.path.join(root, "Process", "**", "*.md"), recursive=True)
if md_paths:
    errors.append(
        "FMT-PROCESS-YAML violated: .md files remain under Process/: "
        + ", ".join(sorted(os.path.relpath(p, root) for p in md_paths)[:5])
    )

# FMT-HANDOFF-YAML: canonical HANDOFF.yaml only.
handoff_yaml = os.path.join(root, "HANDOFF.yaml")
handoff_md = os.path.join(root, "HANDOFF.md")
if not os.path.isfile(handoff_yaml):
    errors.append("HANDOFF.yaml is missing (canonical handoff must be YAML)")
if os.path.exists(handoff_md):
    errors.append("HANDOFF.md must not exist after MIG-PROCESS-YAML-2026")

PARAM_RULES = {
    "P1": ("rule", "measurement"),
    "P2": ("forbidden_action", "detection_method"),
    "P3": ("invariant", "verification_method"),
    "P4": ("limit", "measurement_method"),
}

for path in std_paths:
    name = os.path.relpath(path, root)
    try:
        with open(path, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{name}: YAML parse error: {exc}")
        continue
    if not isinstance(doc, dict):
        errors.append(f"{name}: root must be a mapping")
        continue
    if str(doc.get("schema_version")) != "2.0.0":
        errors.append(f"{name}: schema_version must be '2.0.0'")
    if doc.get("artifact_type") != "PROCESS_STANDARD":
        errors.append(f"{name}: artifact_type must be PROCESS_STANDARD")
    standard = doc.get("standard") or {}
    control = standard.get("control") or {}
    if not control.get("process_id"):
        errors.append(f"{name}: standard.control.process_id is missing")
    if not re.match(r"^\d+\.\d+\.\d+$", str(control.get("standard_version", ""))):
        errors.append(f"{name}: standard.control.standard_version must be semver")
    for key, subkeys in (
        ("purpose", ("process_objective", "expected_outcome")),
        ("preconditions", ("required_previous_process_status", "required_gate")),
        ("scope", ("in_scope", "out_of_scope", "allowed_actions", "forbidden_actions")),
        ("outputs", ("artifact_ids_types", "required_sections_fields", "required_hash")),
        ("review_requirements", ("independent_reviewer", "required_qa_verdict_severity")),
        ("ocap", ("violation_counter_key", "human_clearance_authority")),
        ("handoff", ("next_process_id", "restrictions")),
    ):
        block = standard.get(key) or {}
        for subkey in subkeys:
            if not block.get(subkey):
                errors.append(f"{name}: standard.{key}.{subkey} is missing")

    params = standard.get("parameters") or {}
    for pid, (f1, f2) in PARAM_RULES.items():
        block = params.get(pid) or {}
        items = block.get("items") or []
        if not items:
            errors.append(f"{name}: standard.parameters.{pid}.items is empty")
            continue
        for idx, item in enumerate(items):
            for required in ("id", "evidence", "severity", f1, f2):
                if not item.get(required):
                    errors.append(
                        f"{name}: parameters.{pid}.items[{idx}].{required} is missing"
                    )

    activities = standard.get("activities") or []
    if not activities:
        errors.append(f"{name}: standard.activities is empty")
    else:
        first = activities[0]
        if first.get("step") != 0:
            errors.append(f"{name}: first activity step must be 0")
        title = str(first.get("title", ""))
        if "Instantiate & Freeze" not in title:
            errors.append(f"{name}: activity 0 must be 'Instantiate & Freeze ...'")

    if not standard.get("acceptance_criteria"):
        errors.append(f"{name}: standard.acceptance_criteria is empty")
    if not standard.get("stop_conditions"):
        errors.append(f"{name}: standard.stop_conditions is empty")

    binding = standard.get("input_binding") or {}
    items = binding.get("items") or []
    if not items:
        errors.append(f"{name}: standard.input_binding.items is empty")
    for idx, item in enumerate(items):
        for required in ("source", "artifacts", "condition"):
            if not item.get(required):
                errors.append(f"{name}: input_binding.items[{idx}].{required} is missing")
        if "artifacts" in item and not isinstance(item["artifacts"], list):
            errors.append(f"{name}: input_binding.items[{idx}].artifacts must be a list")

    counter_rules = (standard.get("counter_policy") or {}).get("rules") or []
    counter_text = "\n".join(counter_rules)
    if not counter_rules:
        errors.append(f"{name}: standard.counter_policy.rules is empty")
    if "PROJECT_STATE.ocap.parameter_counters" not in counter_text:
        errors.append(f"{name}: counter_policy.rules must mention parameter_counters")
    if "reset" not in counter_text.lower():
        errors.append(f"{name}: counter_policy.rules must mention reset authority")

    feedback_rules = (standard.get("feedback_cascade") or {}).get("rules") or []
    if not feedback_rules:
        errors.append(f"{name}: standard.feedback_cascade.rules is empty")

    living_rules = (standard.get("living_standard") or {}).get("rules") or []
    living_text = text_of({"living_standard": living_rules})
    if not living_rules:
        errors.append(f"{name}: standard.living_standard.rules is empty")
    for marker in ("artifact mở run (hoạt động 0)", "derived_from", "instantiate_sha256"):
        if marker not in living_text:
            errors.append(f"{name}: living_standard.rules missing marker '{marker}'")

    body_text = text_of(standard)
    if "Standard instantiate là một phần output của run" in body_text:
        errors.append(f"{name}: legacy 'output của run' wording must be removed")
    if re.search(r"(?m)^\s*\|", body_text) or "|---" in body_text:
        errors.append(f"{name}: Markdown table syntax still present (must be structured YAML)")

# Input dependency matrix coverage
matrix_path = os.path.join(root, "Governance", "QGP", "INPUT_DEPENDENCY_MATRIX.yaml")
if not os.path.isfile(matrix_path):
    errors.append("Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml is missing")
else:
    try:
        with open(matrix_path, encoding="utf-8") as f:
            matrix = yaml.safe_load(f)
        procs = matrix.get("processes", {})
        expected = {os.path.basename(os.path.dirname(p)) for p in std_paths}
        missing = sorted(expected - set(procs))
        if missing:
            errors.append(f"INPUT_DEPENDENCY_MATRIX missing processes: {missing}")
        for pid, data in procs.items():
            if not data or not data.get("upstream"):
                errors.append(f"INPUT_DEPENDENCY_MATRIX[{pid}] has no upstream entries")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"INPUT_DEPENDENCY_MATRIX.yaml parse error: {exc}")

# PROJECT_STATE schema
state_path = os.path.join(root, "PROJECT_STATE.yaml")
if not os.path.isfile(state_path):
    errors.append("PROJECT_STATE.yaml is missing")
else:
    try:
        with open(state_path, encoding="utf-8") as f:
            state = yaml.safe_load(f) or {}
        ocap = state.get("ocap", {}) or {}
        if "parameter_counters" not in ocap:
            errors.append("PROJECT_STATE.ocap.parameter_counters is missing")
        if "reset_ledger" not in ocap:
            errors.append("PROJECT_STATE.ocap.reset_ledger is missing")
        policy = ocap.get("counter_policy", {}) or {}
        if policy.get("agent_may_reset") is not False:
            errors.append("PROJECT_STATE.ocap.counter_policy.agent_may_reset must be false")
        fb = state.get("feedback", {}) or {}
        for key in ("affected_processes", "root_cause_chain"):
            if key not in fb:
                errors.append(f"PROJECT_STATE.feedback.{key} is missing")
        ps = state.get("process_standards", {}) or {}
        if ps.get("living") is not True:
            errors.append("PROJECT_STATE.process_standards.living must be true")

        # If the migration is implemented, its manifest must cover every standard.
        afp = state.get("artifact_format_policy", {}) or {}
        migration = afp.get("migration", {}) or {}
        mig_status = str(migration.get("status", ""))
        if mig_status.startswith(("implemented", "completed")):
            manifest_rel = migration.get("manifest")
            if not manifest_rel:
                errors.append("artifact_format_policy.migration.manifest is missing")
            else:
                manifest_path = os.path.join(root, manifest_rel)
                if not os.path.isfile(manifest_path):
                    errors.append(f"Migration manifest not found: {manifest_rel}")
                else:
                    with open(manifest_path, encoding="utf-8") as mf:
                        manifest = yaml.safe_load(mf) or {}
                    entries = manifest.get("entries") or []
                    by_new = {e.get("new_path"): e for e in entries}
                    expected_paths = {os.path.relpath(p, root) for p in std_paths}
                    missing_entries = sorted(expected_paths - set(by_new))
                    if missing_entries:
                        errors.append(
                            f"Migration manifest missing standards: {missing_entries}"
                        )
                    for rel in sorted(expected_paths & set(by_new)):
                        entry = by_new[rel]
                        if entry.get("content_parity") != "STRUCTURED_PASS":
                            errors.append(
                                f"Migration manifest {rel}: content_parity must be STRUCTURED_PASS"
                            )
                        if entry.get("coverage") != "PASS":
                            errors.append(f"Migration manifest {rel}: coverage must be PASS")
                        actual = hashlib.sha256(
                            open(os.path.join(root, rel), "rb").read()
                        ).hexdigest()
                        if actual != entry.get("new_sha256"):
                            errors.append(
                                f"Migration manifest {rel}: new_sha256 mismatch"
                            )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"PROJECT_STATE.yaml parse error: {exc}")

if errors:
    for e in errors:
        print(f"FAIL: {e}")
    sys.exit(1)

print(
    f"[CI-PROCESS-STANDARDS] PASSED: {len(std_paths)} structured YAML standards, "
    "P1-P4 arrays, activity 0, structured §13, no .md under Process, HANDOFF.yaml canonical."
)
PY
}

if [ "$RUN_SELF_TEST" = "1" ]; then
  echo "[CI-PROCESS-STANDARDS] Running check on workspace..."
  check_all "$REPO_ROOT"

  TMP_DIR=$(mktemp -d)
  trap 'rm -rf "$TMP_DIR"' EXIT
  mkdir -p "$TMP_DIR/Process/P01-REQ" "$TMP_DIR/Governance/QGP"
  cat > "$TMP_DIR/Process/P01-REQ/PROCESS_STANDARD.yaml" <<'EOF'
schema_version: "2.0.0"
artifact_type: "PROCESS_STANDARD"
artifact_id: "P01-REQ"
standard:
  control:
    process_id: "P01-REQ"
    standard_version: "1.0.0"
  parameters:
    P1:
      items:
        - id: "P01-P1-01"
EOF
  cat > "$TMP_DIR/Process/P01-REQ/PROCESS_STANDARD.md" <<'EOF'
# PROCESS_STANDARD — P01-REQ (forbidden legacy file)
EOF
  cat > "$TMP_DIR/HANDOFF.yaml" <<'EOF'
schema_version: "1.0.0"
artifact_type: "HANDOFF"
EOF
  cat > "$TMP_DIR/Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml" <<'EOF'
processes:
  P01-REQ:
    upstream:
      - source: test
        artifacts: ["x"]
        condition: "y"
EOF
  cat > "$TMP_DIR/PROJECT_STATE.yaml" <<'EOF'
ocap:
  parameter_counters: {}
  reset_ledger: []
  counter_policy:
    agent_may_reset: true
feedback:
  affected_processes: []
  root_cause_chain: []
process_standards:
  living: false
EOF

  if check_all "$TMP_DIR" >/dev/null 2>&1; then
    echo "[CI-PROCESS-STANDARDS] SELF-TEST FAILED: incomplete structured standards / .md residue were NOT caught!"
    exit 1
  fi
  echo "[CI-PROCESS-STANDARDS] SELF-TEST PASSED: missing structured fields, .md residue, invalid counter policy blocked."
else
  check_all "$REPO_ROOT"
fi
