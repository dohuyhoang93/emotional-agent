# REVIEW-REQ-CORE-2026-001 — P02 Independent Requirement Review

> **Process:** `P02-REQ-REVIEW` · **Run:** `RUN-SDD-2026-001-P02-001` · **Cycle:** `SDD-2026-001`
> **Mode:** `read-only` đối với `REQ-CORE-2026-001.md` · **Reviewer độc lập** với executor `P01`.
> **Living standard:** `Process/P02-REQ-REVIEW/RUNS/RUN-SDD-2026-001-P02-001-STANDARD.yaml`
> (`instantiate_sha256: 77a8560e9fe3c8aef180fa455fa9748165b1eeca8b233a76789294ace2c6555d`).

---

## 1. Review Control

| Trường | Giá trị |
|---|---|
| Artifact được review | `Documents/Requirements/REQ-CORE-2026-001.md` |
| REQ status | `Draft` (P01 → `review_pending`) |
| REQ SHA256 (tại review) | `170217b266e009cc09672bd2870ef7e88120df19dcb05c208142894bc900dbf1` |
| SHA256 trong `HANDOFF.yaml` | `170217b2…bdbf1` — **khớp** |
| Source incident | `INC-032_EngineEdit_Silent_Rollback.md` SHA256 `83eb2271…a04690` — **khớp** giữa REQ §frontmatter và file thật |
| Executor P01 (nguồn) | `cmdcode-agent-54d9a6b5` / session `54d9a6b5-b19a-4adc-be81-addfae59922a` |
| Reviewer P02 | `cmdcode-agent-ecc0ee10` / session `ecc0ee10-31b0-4a64-a5c8-ce45bb7fb996` |
| Independence | **Đạt** — `actor_id` + `session_id` khác executor; read-only; không ký G1 |
| Bản instantiate standard (R2) | `RUN-SDD-2026-001-P02-001-STANDARD.yaml`, frozen, `instantiate_sha256 77a8560e…6555d` |
| OCAP / FEEDBACK | `clear` / `clear` (không có counter, không có FBK) |
| Verdict | **PASS_WITH_CONDITIONS** (0 BLOCKER, 0 HIGH) |

**Input binding (R1) — đã xác minh:**

| Process | Artifact | Version/Status | SHA256 | Gate |
|---|---|---|---|---|
| P01-REQ | `REQ-CORE-2026-001.md` | Draft | `170217b2…bdbf1` | none (P02 gate_required=null) |
| P01-REQ | `RUN-SDD-2026-001-P01-002.yaml` | completed_pending_review | `72f29ee6…8f5ef5` | none |
| P01-REQ | `RUN-SDD-2026-001-P01-002-STANDARD.yaml` | frozen | `d2585538…236cf` (instantiate) | none |
| Incident | `INC-032_EngineEdit_Silent_Rollback.md` | open (critical) | `83eb2271…a04690` | none |

---

## 2. Review Basis

- `Process/P02-REQ-REVIEW/PROCESS_STANDARD.yaml` v1.0.0 + bản instantiate run.
- `AGENTS.md` §5/§9 (bất biến kỹ thuật, conventions), §1 (thứ tự ưu tiên).
- `Governance/QGP/QA_GATE_PROTOCOL.md` §6 (G1 exit), §7–§8 (D01/D02/D04/D10/D12/D14), §11 (verdict).
- `Governance/QGP/PROFILES/emotional-agent.yaml` (EA-* invariants, T2).
- `Governance/QGP/DOMAIN_PACKS/snn-rl-research.md` (I-EA-D01/D02/D05/D06/D12).
- `Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml` (P02 upstream).
- Hiện trạng mã nguồn/metrics được REQ trích dẫn (đối chiếu trực tiếp, không rubber-stamp).

---

## 3. Kiểm chứng bằng chứng hiện trạng (P1-02 — không rubber-stamp)

Mọi bằng chứng REQ nêu đã được **mở lại trên file thật** trong run này:

| # | REQ claim | Xác minh độc lập | Kết luận |
|---|---|---|---|
| E1 | `edit()` đọc `self.state.version` **sau** `yield` | `../theus/theus/engine.py:1395-1435`: `yield self._context` → `current_ver = self.state.version` → `compare_and_swap` | **Đúng** |
| E2 | property `state` gọi `_sync_registry_from_core()` | `engine.py:436-449`: `synced = self._sync_registry_from_core()` trong read path | **Đúng** |
| E5 | 6 call-site `engine.edit()` | `grep` → dòng 93,144,158,225,298,326 trong `src/agents/rl_agent.py` | **Đúng** |
| E7 | Q-learning skip khi obs/action/net None | `rl_processes.py:243-263`: return `{'td_error': 0.0}` ở 3 nhánh | **Đúng** |
| E8 | `heavy_q_table` DEPRECATED, metric đo trường cũ | `src/core/context.py:102` comment DEPRECATED; `p_enrich_metrics.py:80-88` `len(heavy_q_table)` | **Đúng** |
| E9 | `outputs=['domain']` nhưng trả `domain.experiments` | `p_aggregate_results.py:7-14, 138-140` | **Đúng** |
| E10 | Dedupe chỉ trên `metrics_history` in-RAM | `p_log_metrics.py:49-66` + `logger.log_episode` | **Đúng** |
| E11 | `_apply(delta)` dùng `setattr` ngoài POP | `rl_agent.py:335-342`; `with engine.edit()` đóng ở 333, `_apply` chạy ở 341-342 | **Đúng** |
| E12 | HEAD `583edf5…`, tree dirty | `git rev-parse HEAD` = `583edf574dbc…`, nhiều file M/D | **Đúng** |
| E6 | 65 dòng / 60 unique; `avg_reward=0` khi wall hit; 0 neural_loss | Chạy lại parser: rows=65, unique=60; last-5 `(ep,avg_reward,wall)=(0,0.0,86)…(4,0.0,33)`; neural_loss rows=0 | **Đúng** |
| — | `neural_loss`/`avg_q_predicted` được ghi khi train chạy | `rl_processes.py:315-319` gán `metrics['neural_loss']`, `metrics['avg_q_predicted']` | **Đúng** (củng cố FR-02/AC-02) |

Chuỗi nhân quả INC-032 được xác nhận trực tiếp trên `observe_reward_and_learn` (`rl_agent.py:314-351`):
`edit()` (326) rollback `previous_observation`/`last_reward` → `combine_rewards` đọc bản cũ →
`update_q_learning` thấy `previous_observation=None` → skip → `_apply` setattr lan giá trị 0 vào metrics.

---

## 4. Đánh giá 6 tiêu chí §4.2 (chất lượng REQ)

| # | Tiêu chí | Kết quả | Ghi chú |
|---|---|---|---|
| Q1 | Vấn đề có thật, có bằng chứng tái lập | **ĐẠT** | E1–E12 xác minh trực tiếp (mục 3) |
| Q2 | Scope `in_scope`/`out_of_scope` rõ | **ĐẠT** | §4 phân tách rõ; loại trừ dashboard/INC-030/hyperparam |
| Q3 | FR đầy đủ, đo được, không khóa giải pháp sớm | **ĐẠT** | FR-01..07; Q1/Q2/Q4/Q5 hoãn cho ADR (P04) — đúng |
| Q4 | NFR định lượng/kiểm chứng | **ĐẠT** | NFR-01..07 có cách đo |
| Q5 | D01/D02 ở mức yêu cầu | **ĐẠT (có điều kiện)** | Bảng đầy đủ, nhưng xem F-01 |
| Q6 | AC đo được + fail-before/pass-after; risk tier & ràng buộc | **ĐẠT** | AC-01..08, risk T2 có lý do |

## 5. Đánh giá chiều QGP G1 (D01/D02/D04/D10/D12/D14)

| Chiều | Kết quả | Căn cứ |
|---|---|---|
| D01 Identity | **ĐẠT (điều kiện F-01)** | §7.1 đủ thực thể; lệch schema metrics (F-01) |
| D02 Lifecycle | **ĐẠT** | §7.2 write/read/at-rest/retention; defect 65/60 được ghi (FR-05) |
| D04 Write-rights (POP) | **ĐẠT** | §9.1 EA-POP-WRITE; E11/_apply đưa vào Q4 để quyết phạm vi |
| D10 Privacy/Retention | **ĐẠT (light)** | NFR-01 (no secret), D02-4 (no hard-delete) — đúng mức T2 |
| D12 Test Integrity | **ĐẠT** | FR-06 fail-before/pass-after; AC-05/07/08; NFR-06 `--retries=0`, no mock ranh giới |
| D14 Auditability | **ĐẠT** | §11 truy vết input→REQ; evidence + hashes; trace xuống P22/P25 |

---

## 6. Findings

### F-01 — Identity metrics record chưa khớp schema trên đĩa (D01/D05) — **MEDIUM**
- **Evidence:** `results/Optimization_Sanity_Check/metrics.jsonl` mọi dòng chỉ có keys `{episode, timestamp, metrics}`, **không có `experiment_id`** (kiểm 65/65 dòng). Trong khi REQ §7.1 + FR-05 + AC-03 khẳng định định danh `(experiment_id, episode_index)`.
- **Impact:** `experiment_id` hiện chỉ ngầm hiểu qua thư mục kết quả (`results/<Experiment>/metrics.jsonl`); dedupe chéo-run và traceability ở mức record chưa được bảo đảm bởi schema.
- **Required action:** Nêu rõ `experiment_id` = container thư mục kết quả **hoặc** yêu cầu thêm trường `experiment_id` vào record + writer; đồng bộ lại REQ §7.1/FR-05/AC-03.
- **Owner:** Human (chốt cách hiểu tại G1) → chi tiết hoá ở P10 SPEC / P16. **Verify:** REQ/spec cập nhật + record có/định nghĩa container.

### F-02 — Bất biến `EA-METRIC-SEMANTICS`/`q-table-growth` lỗi thời (D01/D12) — **MEDIUM**
- **Evidence:** E8 — `heavy_q_table` DEPRECATED (`context.py:102`), metric `debug_q_table_size` luôn 0 với kiến trúc V3. Profile (dòng 52-53) và Domain Pack §10 vẫn khẳng định "`debug_q_table_size` phải tăng khi học / q-table-growth".
- **Impact:** Nếu giữ nguyên, G4/G5 có nguy cơ codify assertion sai (gaming ngược). REQ §1.2/Q3 đã đề xuất thay bằng `neural_loss`/`avg_q_predicted` — hướng đúng.
- **Required action:** Human **chính thức sửa** `EA-METRIC-SEMANTICS` (profile) + `INC-032` để thay "q_table-growth" bằng "neural_loss/avg_q_predicted hiện diện" (hoặc nêu rõ phạm vi nếu giữ q_table cho legacy social learning). Không sửa tại chỗ baseline đã duyệt — dùng amendment/revision có Human sign.
- **Owner:** Human Architect tại G1. **Verify:** profile/INC revision hash mới khớp; REQ §1.2 khớp văn bản mới.

### F-03 — FR-03 vs AC-02 lệch về dấu/ngữ nghĩa (D11/testability) — **LOW**
- **Evidence:** FR-03 yêu cầu `avg_reward` "ngược dấu với penalty"; AC-02 chỉ assert `avg_reward != 0`. Với intrinsic reward dương, FR-03 có thể quá chặt.
- **Required action:** Thống nhất: hoặc AC-02 assert thêm dấu, hoặc FR-03 hạ thành "`!= 0` và không lấy giá trị mặc định/đã rollback". Owner: P01 revision / P10 SPEC.

### F-04 — Baseline dirty ảnh hưởng Candidate SHA (D14/process) — **LOW (ghi nhận, không phải lỗi REQ)**
- **Evidence:** HEAD `583edf5…` + working tree dirty (E12). Đã là Q6 của REQ.
- **Required action:** Chốt cách tạo Candidate SHA sạch trước P22/P23/P25 để verify đúng SHA. Owner: P22 executor + Human.

> Không có finding `BLOCKER`/`HIGH`. Điều kiện của `PASS_WITH_CONDITIONS`:
> **C-01** (F-01) chốt định nghĩa `experiment_id` — đóng **trước khi ký G1** (chỉnh wording REQ).
> **C-02** (F-02) Human amendment `EA-METRIC-SEMANTICS`+`INC-032` — đóng **tại G1** trước khi ký.
> **C-03** (F-03) thống nhất FR-03/AC-02 — đóng trước P10 (SPEC). **C-04** (F-04) — trước P22.

---

## 7. Đánh giá P01 (đối chiếu P1–P4 của P01-REQ)

| Param | Kết quả | Căn cứ |
|---|---|---|
| P01-P1-01 (đủ mục §4.1) | **ĐẠT** | Bối cảnh/stakeholder/mục tiêu/scope/FR/NFR/D01/D02/AC/constraints/risk đầy đủ |
| P01-P1-02 (AC đo được) | **ĐẠT** | AC-01..08 có lệnh/metric/fail-before-pass-after |
| P01-P1-03 (D01/D02) | **ĐẠT** (kèm F-01) | §7 điền rõ; F-01 là tinh chỉnh schema |
| P01-P2-01 (không khóa giải pháp) | **ĐẠT** | Q1/Q2/Q4/Q5 để ADR quyết; không chốt library/DB |
| P01-P2-02 (không sửa code/baseline) | **ĐẠT** | `git status` chỉ thêm REQ/RUN/STANDARD mới; không sửa `src/`,baseline |
| P01-P3-01 (không tự duyệt) | **ĐẠT** | REQ Draft, G1 chưa ký |
| P01-P3-02 (AC có phép đo) | **ĐẠT** | 100% AC có metric/lệnh |
| P01-P3-03 (không mâu thuẫn bất biến/lock giải pháp) | **ĐẠT (kèm F-02)** | Không vi phạm POP/heavy/delta; F-02 là xung đột với invariant lỗi thời, đã được REQ escalate đúng |
| P01-P4-01 (1 process in_progress, không vượt scope) | **ĐẠT** | Chỉ P01 active; scope bám INC-032 + 2 finding phụ |

---

## 8. QA Verdict

**PASS_WITH_CONDITIONS** — 0 `BLOCKER`, 0 `HIGH`.

REQ-CORE-2026-001 đạt chuẩn chất lượng yêu cầu: vấn đề có thật và được chứng minh tái lập; scope/FR/NFR/AC
rõ và đo được; D01/D02 điền đủ; không khóa giải pháp sớm; truy vết input đầy đủ. Reviewer **không rubber-stamp**:
đã mở lại toàn bộ E1–E12 và chuỗi nhân quả `edit()`→learning trên mã nguồn thật.

Điều kiện chuyển tiếp (blocking cho G1, owner rõ ràng):
- **C-01 / F-01** (MEDIUM): định nghĩa `experiment_id` cho metrics record — Human chốt wording trước ký G1.
- **C-02 / F-02** (MEDIUM): Human amendment `EA-METRIC-SEMANTICS` + `INC-032` (q_table→neural_loss) tại G1.
- **C-03 / F-03** (LOW): thống nhất FR-03/AC-02 trước P10. **C-04 / F-04** (LOW): Candidate SHA sạch trước P22.

## 9. Recommendation

1. Human Architect xử lý **C-01** và **C-02** như một phần của việc ký `G1` (P03-G1): chốt định nghĩa identity
   metrics và ban hành amendment cho invariant lỗi thời (không sửa tại chỗ baseline — tạo revision + hash mới).
2. Executor P01 (nếu cần) chỉnh wording FR-03/AC-02 (F-03) ở revision P10 hoặc cập nhật REQ có kiểm soát.
3. `P03-G1` được đánh dấu `ready`; **reviewer P02 không ký G1** — quyền ký thuộc Human.
4. R4 của review run: reviewer tự xác nhận bản instantiate (`77a8560e…`) đã khóa 100% P1–P4, đối soát đủ
   input/FEEDBACK/OCAP theo `r4_policy.review_runs`.

---

## 10. R4 — Xác nhận bản instantiate (review run)

- Standard instantiate `RUN-SDD-2026-001-P02-001-STANDARD.yaml` khóa **100%** `P02-P1-01..03`, `P02-P2-01`,
  `P02-P3-01..02`, `P02-P4-01` từ `PROCESS_STANDARD.yaml` gốc (không cắt giảm, không hạ severity).
- `derived_from` phản ánh đúng: source standard `1530d2f0…`, AGENTS.md `c42316ae…`, profile `940528b0…`,
  domain pack `b620ddde…`, input matrix `8358d09c…`, QA protocol `6032a8cb…`, SDD port `0bd5bdf3…`;
  upstream P01 (REQ `170217b2…`, run `72f29ee6…`, standard `d2585538…`); FEEDBACK/OCAP inactive.
- Tự xác nhận hợp lệ theo `PROJECT_STATE.process_standard_policy.r4_policy.review_runs`
  (self_confirmation_allowed: true) — **không** miễn trừ điều kiện độc lập với executor nguồn (đã đạt).

---

_Reviewer: `cmdcode-agent-ecc0ee10` · Session: `ecc0ee10-31b0-4a64-a5c8-ce45bb7fb996` · Run: `RUN-SDD-2026-001-P02-001` · read-only với REQ._
