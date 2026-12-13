# QGP — Independent QA Gate Protocol (Core, project-agnostic)

> **Phiên bản:** `0.3.1`
> **Trạng thái:** `Approved` — baseline port `SDD-PORT-2026-001` (2026-12-13); nội dung Core giữ nguyên QGP v0.3.1, không mang lịch sử phê duyệt upstream.
> **Phạm vi:** mọi dự án, mọi loại thay đổi, toàn vòng đời SDD v3.1 (26 Process, `G1→G9` + Observe/Evaluate)
> **Liên quan:** SDD Guide v3.1 (`AGENTS.md` v3.1.0, `Process/P01..P26/`), `DIMENSION_CATALOG.yaml`, `GATE_MATRIX.yaml`, `CHANGE_CLASS_MATRIX.yaml`, `PROFILE_TEMPLATE.yaml`, `QA_REPORT_TEMPLATE.md`, `DOMAIN_PACKS/*`
> **Nguyên tắc thiết kế:** Core trung lập dự án; tri thức miền nằm ở **Domain Pack**; cấu hình dự án nằm ở **Profile**. Không hard-code đặc thù của bất kỳ dự án nào vào Core.

---

## 1. Mục đích & phạm vi

QGP chuẩn hóa **thẩm định QA độc lập** tại từng cổng của SDD v3.1 (`G1–G9` qua các process Review `P02/P05/P08/P11/P14/P17/P20/P23/P25`) và hậu kiểm `Observe/Evaluate`. QGP trả lời 4 câu hỏi cho mỗi cổng:

1. **Ai** thẩm định (độc lập, thẩm quyền)?
2. **Kiểm gì** (dimension + invariant theo risk tier/domain)?
3. **Bằng chứng nào** là đủ (tái lập, định lượng)?
4. **Kết luận gì** (verdict/severity/điều kiện) và vòng đời finding ra sao?

QGP **không thay thế** SDD v3; nó cung cấp giao thức QA độc lập cho toàn chuỗi process và gate.

---

## 2. Nguyên tắc (bất biến, không đổi theo dự án)

1. **Độc lập:** QA ≠ tác nhân soạn; QA read-only với artifact; không tự phê duyệt.
2. **Bằng chứng thắng ý kiến:** kết luận phải tái lập được (lệnh, exit code, log, SHA).
3. **Không rubber-stamp:** "khớp tài liệu" không phải bằng chứng đúng đắn.
4. **Được challenge ADR/REQ/SPEC đã duyệt** nếu sai bản chất; phê duyệt của người không miễn trừ lỗi thiết kế.
5. **Risk-proportional:** độ sâu theo risk tier + domain + change class.
6. **Default-deny:** thiếu bằng chứng/định nghĩa ⇒ không PASS.
7. **Bất biến & tái xác minh:** sửa sau gate ⇒ Candidate SHA mới ⇒ QA chạy lại.
8. **Không phá gate cũ:** QGP áp dụng cho artifact/gate mới; không hồi tố làm hỏng baseline đã duyệt trừ khi có amendment.

---

## 3. Kiến trúc 3 lớp

```
QGP Core      : dimensions, gates, verdict, evidence, independence (file này)
QGP Profile   : khai báo dự án (risk tier, domain packs, tech stack, waivers) — PROFILES/*.yaml
Domain Pack   : tri thức miền (SNN-RL, Fintech, Healthcare, SaaS, API, ML...) — DOMAIN_PACKS/*.md
```

Quy tắc: Core chỉ chứa nội dung phổ quát; mọi đặc thù dự án/miền phải nằm ở Profile/Domain Pack.

---

## 4. Thuật ngữ & mức chuẩn

- **MUST / MUST NOT**: bắt buộc.
- **SHOULD / SHOULD NOT**: khuyến nghị mạnh; nếu bỏ phải ghi lý do.
- **MAY**: tùy chọn.
- **Artifact**: REQ/ADR/SFMECA/SPEC/TEST_SPEC/APR/TASK/code/log.
- **Candidate SHA**: commit cố định được thẩm định.
- **Delta review**: thẩm định phần thay đổi kể từ gate gần nhất.

---

## 5. QA Charter (độc lập & thẩm quyền)

- QA MUST là **tác nhân/session khác** tác nhân soạn (AI hoặc người). Nếu cùng session ⇒ **INVALID**.
- QA MUST **không sửa** artifact đang thẩm định; chỉ đọc/chạy.
- QA **không ký gate**; Human ký. QA có **quyền veto (BLOCKED)**.
- Human **chỉ được override** một BLOCKED bằng văn bản ghi rõ: lý do, risk acceptance, người chịu trách nhiệm, thời hạn; ghi vào APR/G5 record.
- QA MUST gắn kết luận với **Candidate SHA + hash artifact**; artifact đổi ⇒ kết luận hết hiệu lực.
- QA SHOULD luân chuyển/đổi góc nhìn sau chuỗi sửa dài (fresh-eyes pass).

---

## 6. Mô hình cổng (SDD v3.1: G1–G9 + Observe/Evaluate)

| Gate | Process | Mục tiêu | QA Process | Điều kiện thoát (tóm tắt) |
|---|---|---|---|---|
| **G1 Requirement** | `P03-G1` | REQ được duyệt | `P02-REQ-REVIEW` | Scope/AC/NFR/out-of-scope rõ, testable, có D01/D02 ở mức yêu cầu |
| **G2 Architecture** | `P06-G2` | Chọn định hướng ADR | `P05-ADR-REVIEW` | ADR có >= 2 phương án, 4 kịch bản, D01/D02/D04/D09; **chưa cấp quyền code** |
| **G3 Risk & Ratify** | `P09-G3` | SFMECA + ratify ADR | `P08-SFMECA-REVIEW` | RPN >= 60 có mitigation được duyệt; residual risk được chấp nhận |
| **G4 Spec Baseline** | `P12-G4` | SPEC baseline | `P11-SPEC-REVIEW` | Hành vi cần đạt & bị cấm rõ, state machine, 4 lớp kịch bản |
| **G5 Test Design** | `P15-G5` | UT/IT Test Design | `P14-TEST-DESIGN-REVIEW` | Test target/assertion/evidence rõ, 14 trường `NotRun`, không codify giả định |
| **G6 Code Design** | `P18-G6` | Code Design baseline | `P17-CODE-DESIGN-REVIEW` | Thiết kế đủ function/object/backend/frontend/DB/contract/observability/test seam; truy vết 100%; **chưa cấp quyền code** |
| **G7 Execution (APR)** | `P21-G7` | TASK + APR | `P20-TASK-REVIEW` | Scope `allowed/forbidden` đầy đủ (contract/generated/mock/migration), hash khớp |
| **G8 Candidate** | `P24-G8` | Candidate SHA | `P23-IMPLEMENT-REVIEW` | Review diff & test code thật trên Candidate SHA; 0 scope creep |
| **G9 Final Release** | `P26-G9` | Final QA & Release | `P25-FINAL-QA` | Tự chạy lại build/test/E2E/perf/security/at-rest trên đúng SHA; Manifest + VERIFY |
| **Observe/Evaluate** | `Post-G9` | Vận hành/hậu kiểm | `Operational Review` | SLO/alert/runbook; sự cố sau G9 mở `INC-*` + REQ mới |

- Gate có thể **gộp** với thay đổi nhỏ (change class), nhưng **không bỏ** dimension bắt buộc của tier hoặc review độc lập.
- Hotfix/incident: cho phép **expedited G7–G9**, bắt buộc lập `INC-*.md` và **retro-G1..G6 trong ≤ N ngày** (Profile quy định N).

---

## 7. Mô hình chiều đánh giá (D01–D16)

Chi tiết câu hỏi/invariant/evidence: [`DIMENSION_CATALOG.yaml`](DIMENSION_CATALOG.yaml).

| ID | Chiều | Trọng tâm |
|---|---|---|
| D01 | Identity & Referential Integrity | định danh bất biến, không dùng attribute mutable, không collision key |
| D02 | Data Lifecycle & Protection | write/read/update/export/archive/backup/restore/retention, at-rest & in-transit |
| D03 | State, Transition & Concurrency | state machine, idempotency, TOCTOU, locking |
| D04 | Authorization, Tenancy & Trust Boundary | authz tầng dữ liệu, collection filter, tenant/owner, least privilege |
| D05 | Contract & Interface Integrity | API/event/schema versioning, error semantics, compatibility |
| D06 | Failure, Recovery & Resilience | fault injection, retry/compensation, backup/restore, DR |
| D07 | Observability & Operability | log/metric/trace, SLO/alert, runbook, rollback |
| D08 | Performance, Scalability & Capacity | index, N+1, load, P95/P99 |
| D09 | Security Threat Model | STRIDE/OWASP, abuse case |
| D10 | Privacy, Regulatory & Retention | PII/PHI/PCI, minimization, erasure, legal hold |
| D11 | Data Quality & Semantics | validation, normalization, units/timezone/locale |
| D12 | Test Integrity, Coverage & Evidence | 4 lớp + negative/state/at-rest, anti-gaming, regression |
| D13 | Change, Migration & Compatibility | migration idempotent, backward compat, flag, rollback |
| D14 | Auditability & Governance | traceability, immutability, audit, approval record |
| D15 | Human Factors / UX / Accessibility | conditional |
| D16 | Supply Chain, Licensing & Dependency | license, CVE, SBOM, pinning |

---

## 8. Ma trận Gate × Dimension

Chi tiết máy đọc: [`GATE_MATRIX.yaml`](GATE_MATRIX.yaml). Tóm tắt: G1 tập trung D01/D02/D04/D10/D12/D14; G2 bao phủ D01–D06/D08–D10/D13; G3 bao phủ hành vi + test; G4 tập trung D05/D12/D13/D14/D16; G5 yêu cầu bằng chứng toàn bộ dimension áp dụng; G6 tập trung D01/D02/D04/D05/D09/D12/D14/D16; G7 tập trung D02/D06/D07/D08/D10; G8–G9 xác minh toàn bộ dimension áp dụng trên Candidate SHA.

---

## 9. Risk tier

| Tier | Đặc điểm | QA | Bằng chứng |
|---|---|---|---|
| **T1** | an toàn/tiền/regulated/multi-tenant/dữ liệu nhạy cảm | QA độc lập + human review, có veto | đầy đủ: negative/adversarial/at-rest/state/perf |
| **T2** | business-critical nội bộ | QA độc lập (AI/human) | đầy đủ theo dimension áp dụng |
| **T3** | tool nội bộ/low impact | automation + spot check | tối thiểu, ghi rõ giảm nhẹ |

Profile MUST khai báo tier; QGP chọn dimension/evidence theo tier.

---

## 10. Change class & Delta review

Chi tiết: [`CHANGE_CLASS_MATRIX.yaml`](CHANGE_CLASS_MATRIX.yaml). Quy tắc chung:

- Mỗi thay đổi MUST khai báo **change class** + **change severity**.
- Thay đổi nhỏ dùng **delta review** (chỉ phần thay đổi + regression), nhưng **dimension bắt buộc theo tier không được bỏ**.
- **Trigger-based re-review** bắt buộc khi: scope change, data-model change, auth change, dependency mới, CVE, incident, performance regression, hoặc sau G5 có sửa code.

---

## 11. Verdict & severity

**Verdict:**
- `PASS` — đủ điều kiện ký gate.
- `PASS_WITH_CONDITIONS` — ký được **chỉ sau** khi điều kiện đóng; điều kiện là blocking cho gate kế.
- `BLOCKED` — không được ký; có ít nhất 1 BLOCKER/HIGH chưa xử lý.

**Severity & tác động gate:**

| Severity | Ý nghĩa | Chặn gate hiện tại? |
|---|---|---|
| **BLOCKER** | vi phạm bất biến/không thể vận hành/an toàn | Có |
| **HIGH** | rủi ro lớn, có thể gây sự cố | Có |
| **MEDIUM** | sai lệch cần sửa | Phải đóng trước gate kế |
| **LOW** | cải thiện/housekeeping | Không |

Điều kiện (`PASS_WITH_CONDITIONS`) MUST có: ID, owner, deadline/SLA, cách xác minh.

---

## 12. Findings lifecycle & re-verification

- Mỗi finding: `ID`, `dimension`, `severity`, `evidence` (file:line / command + exit code / log), `impact`, `required action`, `owner`, `status` (`open|fixed|verified|waived`).
- Sửa ⇒ **Candidate SHA mới** ⇒ QA **re-verify toàn bộ** (không "pass một phần").
- Mỗi fix MUST có **regression test** (fail trước, pass sau) hoặc bằng chứng tương đương.
- Waiver MUST do Human phê duyệt, ghi lý do + phạm vi + thời hạn.
- Lịch sử finding/re-verify lưu trong QA report + `Documents/QA/README.md` (chu kỳ v3) / `QA/README.md` (v2 archive).

---

## 13. Chuẩn bằng chứng

- **Tái lập:** lệnh + thời điểm + môi trường + exit code + log.
- **Định danh:** Candidate SHA, phiên bản artifact/hash, phiên bản dependency.
- **Định lượng:** số liệu (test counts, P95, error rate, RPN), không "có vẻ ổn".
- **Đối kháng:** negative/abuse/IDOR/tenant/at-rest/state tests — không chỉ happy path.
- **Không che giấu:** fail-fast; log đầy đủ; không suppress lỗi.
- "Full suite xanh" là điều kiện cần, **không đủ**.

---

## 14. Stop conditions (áp dụng mọi dự án)

Dừng và báo cáo khi:
1. Thiếu/không rõ **business identity** hoặc **data lifecycle** ở G1/G2/G3.
2. Dùng thuộc tính mutable/derived làm identity, hoặc unique key có thể va chạm giữa loại đối tượng → G2/G3.
3. Bảo vệ dữ liệu chỉ ở read/export, không at-rest/backup/retention; hoặc control (trigger/RLS) cản remediation → G3/G4.
4. Scope G7 (APR) thiếu file bắt buộc (contract/generated/mock/migration) → G7.
5. Bằng chứng không tái lập, hoặc test "codify giả định" → G8/G9.
6. Không có QA độc lập / QA trùng tác nhân soạn → mọi gate.

---

## 15. Artifacts

```
Governance/QGP/
  QA_GATE_PROTOCOL.md
  DIMENSION_CATALOG.yaml
  GATE_MATRIX.yaml
  CHANGE_CLASS_MATRIX.yaml
  PROFILE_TEMPLATE.yaml
  DOMAIN_PACKS/<domain>.md
  PROFILES/<project>.yaml
  QA_REPORT_TEMPLATE.md
  AGENTS-AMENDMENT-PROPOSAL.md (superseded by AGENTS.md v3.1.0)
Documents/QA/README.md (SDD v3)
QA/README.md (SDD v2.1 archive)
```

---

## 16. Adoption & versioning

- QGP Core đổi phiên bản khi thay đổi dimension/gate/verdict (semver).
- Domain pack/Profile đổi độc lập.
- Áp dụng: (1) Human duyệt Core + template; (2) tạo Profile cho dự án; (3) gắn với 26 Process Standards (`Process/P01..P26/`); (4) đánh giá hiệu quả.
- QGP **không tự sửa** `AGENTS.md`; mọi thay đổi hiến pháp phải có Human Architect approval.

---

## 17. Bộ đếm vi phạm tích lũy, OCAP reset & FEEDBACK cascade

### 17.1. Bộ đếm tích lũy cho mọi parameter
- Mọi `parameter_id` (`P1–P4`) trong mỗi `PROCESS_STANDARD.yaml` có một bộ đếm vi phạm **tích lũy qua tất cả run**, lưu tại `PROJECT_STATE.ocap.parameter_counters["<CYCLE>/<PROCESS>/<PARAMETER_ID>"]`.
- Mỗi vi phạm MUST tăng bộ đếm thêm 1 và ghi `last_violation`, `last_run`, `severity`; không có cơ chế tự giảm trừ khi OCAP reset.
- Ngưỡng **3** vi phạm cùng `parameter_id` ⇒ block process + lập `OCAP-*.md`; vi phạm lần 1 gây hậu quả nghiêm trọng (mất dữ liệu, lộ secret, vượt quyền, sửa baseline/APR trái phép) ⇒ block ngay.
- **OCAP là cơ quan duy nhất được reset** bộ đếm, sau khi remediation được xác minh và Human phê duyệt; mỗi lần reset ghi `ocap.reset_ledger` (counter_key, reset_by, reset_at, reason, evidence SHA256, ocap_id).
- QA MUST kiểm tra bộ đếm được tăng đúng và không bị reset trái phép trước khi verdict.

### 17.2. FEEDBACK cascade (lan ngược)
- Khi process sau phát hiện output của process trước sai bản chất, MUST phát hành `FBK-*.md` và đặt `feedback.status = blocked`.
- FBK MUST chứa: `root_cause_chain`, `affected_processes`, artifact/hash liên quan, hành động khắc phục, danh sách Gate/hash phải ký lại.
- Trạng thái `feedback` MUST được đánh dấu trên **mọi process trước đó có liên quan đóng góp vào lỗi**, không chỉ process liền trước; các process này chạy lại bằng Run mới trước khi được dùng làm input hợp lệ.
- QA của process bị đánh dấu MUST xác minh FBK đã đóng và Gate/hash đã ký lại; nếu chưa ⇒ `BLOCKED`.
- Ví dụ: P14 chặn P13 do lỗi từ P10 ⇒ FBK đánh dấu P13 + P10; chạy lại P10 rồi P13, ký lại G4 (nếu hash đổi) + G5 trước khi P14 chạy lại.

---

## 18. Input Binding & Living Process Standard

### 18.1. Input Binding
- Mỗi process MUST lấy output đã Gate duyệt của process liền trước **và của tất cả process liên quan trước đó** làm nguyên liệu đầu vào.
- Danh sách canonical: `Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml`; bản nhúng tường minh ở `§13.1` của từng `PROCESS_STANDARD.yaml`.
- Thiếu input/không khớp version/SHA256 ⇒ `Blocked`. QA MUST xác minh input binding trước khi review.

### 18.2. Living Process Standard
- `PROCESS_STANDARD.yaml` là **standard sống**: trước mỗi run, executor MUST tái lập từ (1) output đã Gate duyệt của process trước + liên quan, (2) role SDD tối cao (`AGENTS.md` + SDD Guide + QGP Profile/Pack + invariants), (3) `FEEDBACK` active, (4) `OCAP` active/vừa reset.
- Bản instantiate MUST ghi `standard_version` mới + `derived_from` + diff; **phải hoàn thành trước mọi hoạt động nghiệp vụ (Activity 0 theo R0–R4 tại `AGENTS.md` §2.5)**.
- QA MUST kiểm tra bản instantiate phản ánh đúng input/FEEDBACK/OCAP trước khi verdict `PASS`; thiếu ⇒ `BLOCKED`.
- **R4 theo loại run (theo `AGENTS.md` §2.5 và §2.3):**
  - **Review/QA run** (`P02/P05/P08/P11/P14/P17/P20/P23/P25`): Reviewer (executor của chính Review run) được **tự chạy và tự xác nhận** bản standard của run khi bản đó đã khóa đúng 100% parameter `P1–P4` từ `PROCESS_STANDARD.yaml` gốc (không cắt giảm/hạ severity) + đối soát đủ input Gate + FEEDBACK + OCAP, ghi rõ trong `RUN-*-STANDARD.yaml` + run log — **không cần actor thứ 3** kiểm riêng. Điều này chấm dứt các condition kiểu `C-P11-06`/`C-P14-06` cho run mới.
  - **Executor authoring run** (`P01/P04/P07/P10/P13/P16/P19/P22`): **giữ nguyên** yêu cầu Reviewer độc lập kế tiếp kiểm bản instantiate của Executor ở R4 (P16→P17, P19→P20, P22→P23).
  - **Ưu tiên diễn giải:** câu legacy §13.4 "với process review, người kiểm MUST khác executor của run review (hoặc Human)" trong 26 `PROCESS_STANDARD.yaml` (giữ nguyên byte-level) được thay bằng quy định tại `AGENTS.md` §2.6 + mục này + amendment; không kích hoạt Stop Condition #6/#19 cho việc Reviewer tự xác nhận standard của chính Review run. Stop Condition #6 vẫn áp cho quan hệ Reviewer-vs-Executor-nguồn.
  - **Human Architect** giữ toàn quyền rà soát lại mọi standard/report tại Gate (G1–G9).

---
_Phiên bản `0.3.1` — Approved (baseline port `SDD-PORT-2026-001`, 2026-12-13; nội dung Core giữ nguyên QGP v0.3.1)._
