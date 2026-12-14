# Documents/QA — QA Index (SDD v3.1.1)

> Sổ mục lục độc lập cho các review/QA theo QGP v0.3.1. Mỗi dòng trỏ tới báo cáo review,
> run record, và verdict. Reviewer không sửa artifact được review.

## Reports

| Gate | Process | Run | Artifact reviewed | Verdict | Report | SHA256 (report) |
|---|---|---|---|---|---|---|
| G1 (approved) | `P02-REQ-REVIEW` | `RUN-SDD-2026-001-P02-001` | `REQ-CORE-2026-001.md` | `PASS_WITH_CONDITIONS` (0 BLOCKER/0 HIGH) | [REVIEW-REQ-CORE-2026-001.md](Reports/REVIEW-REQ-CORE-2026-001.md) | `f6606bb165c76b79ca4ab0f2f2443b795c5de48812cad9c5f31658dfcbe2d6c0` |
| G2 (ready to prepare) | `P05-ADR-REVIEW` | `RUN-SDD-2026-001-P05-001` | `ADR-007_EngineEdit_WritePath_And_Metrics_Lifecycle.md` (rev 2) | `PASS` (0 BLOCKER / 0 HIGH / 0 MEDIUM / 3 LOW) | [REVIEW-ADR-007.md](Reports/REVIEW-ADR-007.md) | `99c91b46f4a8ba8a5362b0380939ffe34c1078628a88213688a418fbd6ddd80e` |

## Findings / open items

| ID | Finding / observation | Severity | Owner | Close before | Status |
|---|---|---|---|---|---|
| C-01 | F-01 (metrics D01: `experiment_id` grounding) | MEDIUM | Human (G1) | G1 | **closed_at_g1** — thêm trường `experiment_id` |
| C-02 | F-02 (`EA-METRIC-SEMANTICS`: q_table→neural_loss amendment) | MEDIUM | Human (G1) | G1 | **closed_at_g1** — `AMEND-EA-METRIC-SEMANTICS-2026-001` |
| C-03 | F-03 (FR-03 vs AC-02 sign) | LOW | P10 SPEC | P10 | open (acknowledged at G1) |
| C-04 | F-04 (clean Candidate SHA) | LOW | P22 IMPLEMENT | P22 | open |
| F-P05-01 | Dedupe `(experiment_id, episode)` scoping "trong run" (RC-05) | LOW | P10 SPEC | P10 | open (non-blocking) |
| F-P05-02 | A-5 "đơn tiến trình" vs ThreadPoolExecutor đa tác nhân (RC-03) | LOW | P07 → P16 | G6 | open (risk handoff) |
| F-P05-03 | D-4 phải mang `aggregated_data` cho `p_plot_results`/`p_analyze_data` (R-P05-01) | LOW | P16 CODE-DESIGN | G6 | open (non-blocking) |

## Evidence

Evidence bundles cho P25/verify lưu tại `evidence/<CYCLE>/`. Xem `evidence/.gitkeep`.
