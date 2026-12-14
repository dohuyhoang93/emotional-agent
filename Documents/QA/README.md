# Documents/QA — QA Index (SDD v3.1.1)

> Sổ mục lục độc lập cho các review/QA theo QGP v0.3.1. Mỗi dòng trỏ tới báo cáo review,
> run record, và verdict. Reviewer không sửa artifact được review.

## Reports

| Gate | Process | Run | Artifact reviewed | Verdict | Report | SHA256 (report) |
|---|---|---|---|---|---|---|
| G1 (pending) | `P02-REQ-REVIEW` | `RUN-SDD-2026-001-P02-001` | `REQ-CORE-2026-001.md` | `PASS_WITH_CONDITIONS` (0 BLOCKER/0 HIGH) | [REVIEW-REQ-CORE-2026-001.md](Reports/REVIEW-REQ-CORE-2026-001.md) | `f6606bb165c76b79ca4ab0f2f2443b795c5de48812cad9c5f31658dfcbe2d6c0` |

## Open conditions

| ID | Finding | Severity | Owner | Close before | Status |
|---|---|---|---|---|---|
| C-01 | F-01 (metrics D01: `experiment_id` grounding) | MEDIUM | Human (G1) | G1 | open |
| C-02 | F-02 (`EA-METRIC-SEMANTICS`: q_table→neural_loss amendment) | MEDIUM | Human (G1) | G1 | open |
| C-03 | F-03 (FR-03 vs AC-02 sign) | LOW | P10 SPEC | P10 | open |
| C-04 | F-04 (clean Candidate SHA) | LOW | P22 IMPLEMENT | P22 | open |

## Evidence

Evidence bundles cho P25/verify lưu tại `evidence/<CYCLE>/`. Xem `evidence/.gitkeep`.
