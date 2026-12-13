# Emotional-Agent — AI Agent Constitution & Operating Policy (SDD v3.1.1)

> [!IMPORTANT]
> **ĐÂY LÀ HIẾN PHÁP HOẠT ĐỘNG CHÍNH THỨC CỦA REPO DÀNH CHO TẤT CẢ TÁC NHÂN AI.**
> Mọi AI Agent tham gia phát triển, bảo trì, kiểm thử, review hoặc vận hành Emotional-Agent
> bắt buộc tuân thủ **Spec-Driven Development Guide v3.1.1** và **QGP v0.3.1**.
>
> 📁 **Trạng thái duy nhất hiện hành:** [PROJECT_STATE.yaml](PROJECT_STATE.yaml)
> 📋 **Bàn giao canonical:** [HANDOFF.yaml](HANDOFF.yaml) *(FMT-HANDOFF-YAML — không có HANDOFF.md)*
> ⚙️ **26 Process Standard:** `Process/P01-REQ/` → `Process/P26-G9/` (`PROCESS_STANDARD.yaml`, `RUNS/`)
> 🧪 **QGP:** [Governance/QGP/QA_GATE_PROTOCOL.md](Governance/QGP/QA_GATE_PROTOCOL.md),
> [PROFILES/emotional-agent.yaml](Governance/QGP/PROFILES/emotional-agent.yaml),
> [DOMAIN_PACKS/snn-rl-research.md](Governance/QGP/DOMAIN_PACKS/snn-rl-research.md)
>
> **Port record:** `SDD-PORT-2026-001` (`2026-12-13`) — bộ khung SDD v3.1.1 được port từ
> `/home/hoang/Demo/thema`, **không mang theo lịch sử/chu kỳ THEMA**. QGP core giữ nguyên;
> nội dung miền (invariant, domain pack, tech stack) viết lại cho nghiên cứu SNN-RL.

---

## 1. Thứ Tự Ưu Tiên & Nguyên Tắc Nền Tảng

### 1.1. Thứ tự ưu tiên khi tài liệu mâu thuẫn
1. Quy định pháp lý, an toàn, bảo mật và bất biến hệ thống (`invariants`).
2. Approval Record (`APR-*.yaml`) hợp lệ cho phạm vi đang thực hiện.
3. Baseline đã phê duyệt (`REQ` / `ADR` / `SFMECA` / `SPEC` / `CODE-DESIGN` / `Test Design`) và `GATE-*.yaml`.
4. Spec-Driven Development Guide v3.1.1 & `Governance/QGP/` v0.3.1.
5. `AGENTS.md` và `Process/Pxx-*/PROCESS_STANDARD.yaml`.
6. `PROJECT_STATE.yaml`, `HANDOFF.yaml`.
7. Chỉ dẫn hội thoại hiện tại (KHÔNG tự động sửa baseline hay mở rộng scope `APR`).

### 1.2. Nguyên tắc bất biến
1. **Process là đơn vị tổ chức công việc:** tài liệu chỉ hoàn tất khi đạt `PROCESS_STANDARD.yaml`
   (P1–P4), qua **Independent Review**, được **Human Gate** ký (khi nằm trước Gate) và cập nhật
   `PROJECT_STATE.yaml` + `HANDOFF.yaml`.
2. **Không tự mở rộng phạm vi:** chỉ thực hiện nội dung trong `APR.approved_scope.allowed`;
   tuyệt đối không chạm `approved_scope.forbidden`. Phát hiện yêu cầu mới → dừng, ghi nhận, chờ Human.
3. **Không tự phê duyệt:** tác nhân tạo artifact/code không bao giờ tự review hoặc tự ký Gate
   `G1–G9`. QA đưa verdict; chỉ Human Architect/Authorized Approver ký `GATE-*.yaml`/`APR-*.yaml`.
4. **Baseline đã duyệt là bất biến:** không sửa tại chỗ `REQ/ADR/SFMECA/SPEC/CODE-DESIGN/TestDesign/APR`.
   Thay đổi → revision mới, tính lại SHA256, đánh giá ảnh hưởng qua `FEEDBACK`.
5. **Không xác nhận dây chuyền:** process sau được quyền challenge và mở `FEEDBACK` về process nguồn;
   "khớp tài liệu trước" không phải bằng chứng đúng.
6. **Completed ≠ Reviewed ≠ Verified ≠ Approved ≠ Released:** các trạng thái tách biệt tuyệt đối.
7. **Fail-fast & bằng chứng tái lập:** cấm nuốt lỗi (`except: pass`), cấm báo `Pass`/`Verified` khi
   thiếu lệnh/exit code/log/SHA thật. Thiếu điều kiện xác minh phải ghi `Blocked` / `Not Verified`.
8. **AGENTS.md là policy, không phải security boundary:** enforcement kỹ thuật qua
   `scripts/ci/check_sdd_v3_state.sh`, `scripts/ci/check_process_standards.sh`, test suite và Human Approval.
9. **Bộ đếm vi phạm tích lũy cho mọi parameter:** mỗi `parameter_id` (P1–P4) của mỗi process có
   bộ đếm tích lũy qua mọi run (`PROJECT_STATE.ocap.parameter_counters`). Chỉ OCAP (Human
   clearance authority) được reset sau remediation đã xác minh — agent tuyệt đối không tự reset.
10. **FEEDBACK lan ngược:** khi process sau phát hiện lỗi trên output của process trước, `FBK-*.md`
    MUST được phát hành và đánh dấu lên **mọi process liên quan đóng góp vào lỗi**, không chỉ process
    liền trước; các process bị đánh dấu phải chạy lại bằng Run mới và ký lại Gate/hash bị ảnh hưởng.
11. **Ràng buộc đầu vào (Input Binding):** mỗi process MUST lấy output đã Gate duyệt của process
    liền trước **và tất cả process liên quan trước đó**; danh sách tường minh ở §13.1 của từng
    `PROCESS_STANDARD.yaml` và `Governance/QGP/INPUT_DEPENDENCY_MATRIX.yaml`. Thiếu input ⇒ `Blocked`.
12. **Standard sống (Living Standard):** mỗi run MUST tái lập (instantiate) standard **trước hoạt
    động nghiệp vụ đầu tiên** (hoạt động 0) từ output đã Gate duyệt + role SDD tối cao + FEEDBACK
    + OCAP; ghi `standard_version`, `derived_from`, diff, `instantiate_sha256`. Cấm backfill.
13. **Không mang lịch sử ngoài repo:** mọi tham chiếu tới THEMA chỉ mang tính cấu trúc/tham khảo;
    quyết định, Gate, run và hash của Emotional-Agent phải tự thân và truy vết được trong repo này.

---

## 2. Điều Phối 26 Process, 9 Gate & Agent Identity

```text
PROPOSAL/INCIDENT ─► P01 REQ ─► P02 REQ REVIEW ─► [P03 G1]
      ─► P04 ADR ─► P05 ADR REVIEW ─► [P06 G2 (Định hướng, chưa code)]
      ─► P07 SFMECA ─► P08 SFMECA REVIEW ─► [P09 G3 (Risk Acceptance + ADR Ratify)]
      ─► P10 SPEC ─► P11 SPEC REVIEW ─► [P12 G4 (SPEC Baseline)]
      ─► P13 UT/IT TEST DESIGN ─► P14 TEST DESIGN REVIEW ─► [P15 G5 (Test Design)]
      ─► P16 CODE DESIGN ─► P17 CODE DESIGN REVIEW ─► [P18 G6 (Code Design Approval)]
      ─► P19 TASK DESIGN ─► P20 TASK REVIEW ─► [P21 G7 (Execution Scope + APR)]
      ─► P22 IMPLEMENT (Candidate SHA) ─► P23 IMPLEMENT REVIEW ─► [P24 G8 (Candidate)]
      ─► P25 FINAL QA (VERIFY trên đúng SHA) ─► [P26 G9 (Release)] ─► OBSERVE & EVALUATE
```

1. **Một process active trong một SDD Cycle:** tại một thời điểm trong cùng `cycle.id`, tối đa **01**
   process ở trạng thái `in_progress`.
2. **Một Executor duy nhất cho mỗi Process Run:** mỗi run lưu `RUN-<CYCLE>-Pxx-<NNN>`, `executor`,
   `actor_id`, `session_id`, `started_at`, `instantiated_at`, `instantiate_sha256`, input/output sha256.
   Mọi hoạt động nghiệp vụ MUST có timestamp sau `instantiated_at`. Đổi executor giữa chừng → đóng run cũ
   (`blocked`/`superseded`), mở run mới và instantiate lại từ đầu; cập nhật `HANDOFF.yaml`.
3. **Phân tách Agent Identity:**
   - Mỗi Process Run MUST mở `session_id` mới tách biệt.
   - Các process Review/QA (`P02`, `P05`, `P08`, `P11`, `P14`, `P17`, `P20`, `P23`, `P25`) MUST do
     **một tác nhân độc lập** thực hiện, `read-only`, `session_id` riêng, `actor_id` khác executor
     của process nguồn. Với Review run, Reviewer được tự xác nhận bản instantiate của chính run khi
     đã khóa đủ P1–P4 + đối soát input/FBK/OCAP (R4 rút gọn).
   - **Không khóa cứng tên tác nhân/model/provider.** Điều kiện: (a) `session_id` độc lập;
     (b) `actor_id` độc lập với executor; (c) `read-only` với artifact được review; (d) không tự ký Gate/APR.
   - Cấm dùng chung session giữa hai process hoặc giữa Executor và Reviewer. Cùng platform **không tự
     động vi phạm**, nhưng cùng agent instance/persona thì **chưa đạt**. Nếu chưa chứng minh được,
     MUST ghi điều kiện mở và không tự tuyên bố độc lập.
4. **Quyền lực của các Gate:**
   - `G2` chỉ chấp nhận định hướng kiến trúc, **KHÔNG** chấp nhận rủi ro và **KHÔNG** cấp quyền code.
   - `G6` chỉ phê duyệt thiết kế mã chi tiết, **KHÔNG** cấp quyền code.
   - `G7` (`APR`) là **cổng duy nhất** cấp quyền triển khai mã nguồn (`P22-IMPLEMENT`), bao gồm mọi
     thay đổi cross-repo trong `../theus/` nếu APR liệt kê tường minh.
   - `G8` chốt Candidate Git SHA đủ điều kiện vào Final QA, chưa cho phép merge/release.
   - `G9` là cổng quyết định cuối cùng cho phép merge/release và đóng chu kỳ.
5. **Thứ tự Living Standard bắt buộc:**
   1. **R0 — Mở run:** ghi `RUN-...`, `executor`, `actor_id`, `session_id`, `started_at`; chưa chạy hoạt động.
   2. **R1 — Xác minh input binding:** đo SHA256 theo §13.1; thiếu/lệch ⇒ `Blocked`.
   3. **R2 — Instantiate (hoạt động 0):** tái lập standard từ output đã Gate duyệt + role SDD tối cao
      + FEEDBACK + OCAP; ghi `standard_version` mới + `derived_from` + diff; tính SHA256 và đóng băng.
   4. **R3 — Thực thi:** chỉ bắt đầu sau R2.
   5. **R4 — Kiểm độc lập:** reviewer khác actor kiểm bản instantiate trước verdict `PASS`.
   - **Cấm:** tạo/bổ sung instantiate sau khi đã chạy bất kỳ hoạt động nào. Vi phạm ⇒ run `INVALID`.

---

## 3. OCAP, FEEDBACK & INCIDENT

1. **OCAP (Process-local, `Documents/OCAP/OCAP-*.md`) & bộ đếm tích lũy:** mỗi `parameter_id` có bộ đếm
   tại `PROJECT_STATE.ocap.parameter_counters["<CYCLE>/<PROCESS>/<PARAMETER_ID>"]`. Mỗi vi phạm ở bất kỳ
   run nào MUST tăng +1 (kèm `last_violation`, `last_run`, `severity`). Chạm ngưỡng **3** (hoặc vi phạm
   lần 1 gây mất dữ liệu/lộ secret/vượt quyền ghi POP/sửa baseline/APR trái phép) → dừng process, đặt
   `ocap.status = blocked`, lập `OCAP-*.md`, báo Human. **Chỉ OCAP/Human được reset** — ghi
   `ocap.reset_ledger` (counter_key, reset_by, reset_at, reason, evidence SHA256, ocap_id).
2. **FEEDBACK (trước G9, `Documents/Feedback/FBK-*.md`):** khi process sau phát hiện sai sót trên output
   của process trước, MUST: (a) `feedback.status = blocked`; (b) phát hành `FBK-*.md` với `root_cause_chain`
   và `affected_processes`; (c) đánh dấu lên **tất cả process liên quan**; (d) chạy lại process nguồn bằng
   Run mới và ký lại mọi Gate/hash bị ảnh hưởng.
   Ví dụ: `P14` chặn output `P13` do lỗi từ `P10` ⇒ FBK đánh dấu cả `P13` **và** `P10`.
3. **INCIDENT (sau G9, `Documents/Incidents/INC-*.md`):** mọi lỗi vận hành/sản phẩm phát hiện sau khi
   chu kỳ đã đóng G9 phải mở `INC-YYYY-NNN` và khởi tạo `REQ` mới (chu kỳ SDD mới). Cấm sửa ngược hồ sơ
   chu kỳ đã đóng.

---

## 4. QGP, Kiểm Thử & Chống Gian Lận

1. **4 Scenario Classes bắt buộc:** `Happy Path`, `Related Path`, `Edge Cases`, `Conflict Cases`.
2. **QGP Dimensions:** trọng tâm T2 của repo: `D01` (định danh experiment/episode), `D02` (vòng đời
   metrics/checkpoint), `D03` (CAS/commit race), `D05` (contract `engine.edit()`/process outputs),
   `D06` (silent failure & recovery), `D08` (commit latency/tensor copy), `D12` (test integrity),
   `D14` (audit/traceability). `D04` được hiểu là **quyền ghi POP**; `D09/D10/D15` áp dụng có điều kiện
   (xem domain pack).
3. **Test Case Schema 14 trường bắt buộc:** `Test ID`, `Requirement ID`, `ADR ID`, `Feature ID`,
   `Scenario Class`, `Preconditions`, `Input`, `Target`, `Expected`, `Actual`, `Assertion`, `Evidence`,
   `Test Status`, `Implementation File` (`<file_path>:<TestFunctionName>`). Không điền trước
   `Actual`/`Evidence`/`Pass` ở `P13`.
4. **Chế tài Anti-Gaming:** Test Case là `INVALID` nếu thiếu/sai `Implementation File`, hàm rỗng/stub,
   mock che ranh giới tích hợp của `IT-DESIGN`, thiếu assertion trên metric/context state, codify giả
   định sai (vd coi `avg_reward = 0` là đúng), hoặc dùng retry che flaky test. Mọi finding đã sửa MUST
   có regression test **fail-before / pass-after**.
5. **Candidate Commit & Verification:** `P22-IMPLEMENT` tạo Candidate Commit SHA → `P23` review trực tiếp
   code/test trên đúng SHA → `P24-G8` chốt Candidate SHA → `P25-FINAL-QA` chạy lại toàn bộ kiểm tra trên
   chính xác SHA đó (`pytest`, sanity run `REQUIRE_ENGINE=1`, `--retries=0` cho E2E dashboard).

---

## 5. Bất Biến Kỹ Thuật & Observability

- ⛔ **CẤM tensor/model/optimizer/buffer lớn trong Domain Context không có tiền tố `heavy_`.**
- ⛔ **CẤM mutate context ngoài `@process` outputs hoặc `with engine.edit()`.**
- ⛔ **CẤM `TheusEngine.edit()` đọc `self.state` sau `yield`:** phải lấy `self._core.state.version`
  **trước** `yield`, rồi `compare_and_swap`. Property `self.state` trigger `_sync_registry_from_core()`
  và **rollback im lặng** mọi write chưa commit (INC-032).
- ⛔ **CẤM `@process` trả full domain dict thay vì delta** (INC-030 — latency O(N²)).
- ⛔ **CẤM metric tổng hợp từ giá trị mặc định/đã rollback:** `avg_reward != 0` khi
  `avg_wall_hit_count > 0`; `debug_q_table_size` phải tăng khi học; `neural_loss` phải xuất hiện.
- ⛔ **CẤM log secret/API key/token hoặc payload nhị phân nhạy cảm.**
- **Heavy Zone:** `heavy_gated_network`, `heavy_snn_context`, `heavy_recorder_buffer` là ví dụ chuẩn;
  mọi trường mới cùng bản chất phải theo quy ước này.
- **Transaction Write Timeout:** `write_timeout_ms=3600000` (60 phút) trong `TheusEngine`
  (`run_experiments.py`) để chu kỳ SNN chuyên sâu (Sleep, Social Learning, Revolution) không bị abort.
- **Headless:** cờ `--headless` chuyển `log_level` sang `silent` và ghi log trực tiếp vào `logs/audit.log`.
- **Structured Logging:** dùng `src/logger.py` (`log`, `log_error`), không `print()` tùy tiện trong process.
- **Metrics:** `results/**/metrics.jsonl` append-only; dashboard đọc file mới nhất qua
  `resolve_metrics_path()`.

---

## 6. Cấu Trúc Thư Mục & Thứ Tự Nạp Context Đầu Phiên

### 6.1. Cấu trúc SDD v3.1.1
- `Process/P01-REQ/` → `Process/P26-G9/` (`PROCESS_STANDARD.yaml`, `RUNS/`)
- `Documents/Requirements/REQ-*.md`
- `Documents/ADR/ADR-*.md`
- `Documents/Risk/SFMECA-*.md`
- `Documents/Specifications/SPEC-*.md`
- `Documents/Designs/DESIGN-*.md`
- `Documents/CodeDesign/CODE-DESIGN-*.md`
- `Documents/TestDesign/UT-DESIGN-*.md`, `IT-DESIGN-*.md`
- `Documents/Tests/TEST_SPEC_*.yaml`
- `Documents/Tasks/TASK-*.md`
- `Documents/Approvals/GATE-*.yaml`, `APR-*.yaml`
- `Documents/Implementations/IMP-*.yaml`
- `Documents/Verification/VERIFY-*.md`
- `Documents/QA/Reports/`, `Documents/QA/evidence/`
- `Documents/OCAP/`, `Documents/Feedback/`, `Documents/Incidents/`
- `Documents/Templates/` (biểu mẫu canonical)

Tài liệu kiến trúc/nghiên cứu hiện hữu (`Documents/Architecture/`, `Documents/RFC/`, `Documents/ADR/`,
`specs/`) được giữ nguyên và dùng làm baseline tham chiếu; không di dời hàng loạt.

### 6.2. Thứ tự nạp context bắt buộc đầu phiên
Agent MUST đọc đúng thứ tự (không nạp lịch sử chat thừa):
1. `AGENTS.md` (file này).
2. `PROJECT_STATE.yaml`.
3. `HANDOFF.yaml`.
4. `OCAP` / `FEEDBACK` đang active (nếu `status != clear`).
5. `APR-*.yaml` / `GATE-*.yaml` liên quan.
6. `Process/<CURRENT_PROCESS>/PROCESS_STANDARD.yaml`.
7. Input artifacts đúng ID/version/SHA256.
8. `Governance/QGP/` (`QA_GATE_PROTOCOL.md`, `DIMENSION_CATALOG.yaml`, `GATE_MATRIX.yaml`,
   `CHANGE_CLASS_MATRIX.yaml`, `PROFILES/emotional-agent.yaml`, `DOMAIN_PACKS/snn-rl-research.md`).
9. **Instantiate standard (hoạt động 0) + đóng băng + ghi `instantiate_sha256`** — chỉ sau khi input +
   Governance đã nạp, trước hoạt động nghiệp vụ đầu tiên.
10. Bằng chứng / test / QA report liên quan trực tiếp.

### 6.3. Định dạng Artifact
1. **FMT-PROCESS-YAML:** mọi artifact trong `Process/**` MUST là YAML; cấm tạo `.md` mới trong `/Process`.
2. **FMT-HANDOFF-YAML:** `HANDOFF.yaml` là canonical duy nhất; `HANDOFF.md` không tồn tại.
3. **FMT-DOCUMENTS-MARKDOWN:** chỉ artifact trong `Documents/**` mới giữ Markdown; các artifact có schema
   YAML (`GATE-*.yaml`, `APR-*.yaml`, `IMP-*.yaml`, `TEST_SPEC_*.yaml`) vẫn giữ YAML.

---

## 7. Điều Kiện Dừng Bắt Buộc (21 Stop Conditions — §18)

Agent **LẬP TỨC DỪNG VÀ BÁO CÁO** khi xảy ra bất kỳ điều kiện nào sau đây:
1. Không có `APR` hợp lệ (tại `P22+`) hoặc `APR`/Gate không khớp baseline/version/SHA256.
2. Thiếu `PROCESS_STANDARD.yaml` hoặc input bắt buộc.
3. Xung đột giữa `REQ`/`ADR`/`SFMECA`/`SPEC`/`CODE-DESIGN`/`DESIGN`/`Test Design` chưa giải quyết.
4. Nhiệm vụ yêu cầu vượt `approved_scope.allowed` hoặc chạm `approved_scope.forbidden`.
5. Baseline đã duyệt bị thay đổi tại chỗ.
6. Không có reviewer độc lập hoặc reviewer trùng executor/session (áp cho quan hệ Reviewer-vs-Executor-nguồn;
   không áp cho việc Reviewer tự xác nhận bản standard của chính Review run khi đã khóa đủ P1–P4).
7. Không thể chạy kiểm thử trên môi trường bắt buộc (`.venv`, Theus editable install) khi chưa có kiểm
   soát thay thế được duyệt.
8. Test vi phạm `Implementation File`, target sai, stub pass, mock che ranh giới thật hoặc assertion giả.
9. Bằng chứng không tái lập hoặc không khớp Candidate SHA.
10. Thiếu/không rõ định danh experiment/episode (`D01`), dùng thuộc tính mutable làm identity.
11. `D02` chỉ có ở read/export mà thiếu at-rest/retention khi áp dụng.
12. Cơ chế bảo vệ (append-only, immutability) cản trở remediation/migration hợp pháp mà chưa có quyết định.
13. Scope G7 (`APR`) thiếu file contract/spec/test bắt buộc (kể cả path cross-repo `../theus/`).
14. Phát hiện nguy cơ mất dữ liệu, lộ secret, vượt quyền ghi POP, phá audit trail hoặc thay đổi ngoài `APR`.
15. `PROJECT_STATE.ocap.status == blocked` hoặc `feedback.status == blocked`.
16. QA kết luận `BLOCKED` hoặc còn finding `BLOCKER`/`HIGH` chưa giải quyết/override văn bản.
17. Không xác định được process hiện tại, approver hoặc trạng thái nguồn đáng tin cậy
    (hoặc `PROJECT_STATE`/`HANDOFF` mâu thuẫn artifact).
18. Thiếu input binding bắt buộc theo §13.1 (kể cả output của process liên quan trước đó) hoặc input
    không khớp version/SHA256 đã Gate duyệt.
19. `PROCESS_STANDARD.yaml` không được tái lập cho run hiện tại (thiếu `standard_version`, `derived_from`,
    diff), hoặc bản instantiate được tạo/ghi sau khi bất kỳ hoạt động nghiệp vụ nào đã chạy.
20. Phát hiện lỗi ở process trước nhưng chưa phát hành `FBK-*.md` hoặc chưa đánh dấu `feedback` lên đủ
    mọi process liên quan (cascade không đầy đủ).
21. Bộ đếm vi phạm tích lũy của một `parameter_id` đã chạm ngưỡng 3 nhưng process vẫn tiếp tục, hoặc có
    dấu hiệu Agent tự reset/xóa counter hay tự đóng OCAP.

---

## 8. Architecture Anchors

| Thành phần / File | Vai trò kiến trúc |
|---|---|
| `run_experiments.py` | Điểm khởi chạy chính; cấu hình `TheusEngine`, inject Context, quét process, kích hoạt Flux workflow |
| `workflows/orchestrator_flux.yaml` | Bản đồ luồng declarative; điều khiển vòng lặp experiment/episode/sleep/social/revolution |
| `experiments.json` / `experiments_sanity.json` | Tham số môi trường, SNN, RL và điều kiện mô phỏng |
| `specs/multi_agent_audit.yaml` | Recipe kiểm toán Theus; ngưỡng an toàn (C, S, A, B) cho neuron potential/weights/traces |
| `src/core/context.py` | Định nghĩa `GlobalContext`, `DomainContext`, `SystemContext` |
| `src/core/snn_context_theus.py` | SNN state, synapse weights, membrane, commitment (`FLUID`, `SOLID`, `REVOKED`) |
| `src/orchestrator/context.py` | Context Orchestration; alias `ctx.domain` → `ctx.domain_ctx` (INC-031) |
| `src/agents/rl_agent.py` | `RLAgent` tích hợp xử lý cảm xúc SNN và Q-learning (6 call-site `engine.edit()`) |
| `src/models/gated_integration.py` | Gated Cross-Attention: Observation + Emotion + SNN State → Q-values |
| `src/coordination/multi_agent_coordinator.py` | Điều phối quần thể đa tác nhân |
| `src/coordination/revolution_protocol.py` | Tiến hoá quần thể: kích hoạt theo performance, cooldown, tổng hợp Ancestor |
| `environment.py` / `src/adapters/environment_adapter.py` | GridWorld phức tạp (tường động, công tắc logic, phần thưởng tò mò) |
| `src/dashboard/server.py` | FastAPI + SocketIO phát metrics realtime từ `results/**/metrics.jsonl` |
| `src/logger.py` | Logger phân cấp (`silent`, `info`, `debug`, `verbose`) có fallback guard |

---

## 9. Conventions That Matter (Bất khả xâm phạm)

### 9.1. Heavy Zone Tensors — Bắt buộc prefix `heavy_`
Mọi PyTorch Tensor, model optimizer và buffer lớn gắn vào Domain Context **BẮT BUỘC** có tên bắt đầu
bằng `heavy_`. Tiền tố này ra lệnh cho Theus Engine bỏ qua deep copy (Zero-Copy), ngăn MemoryError/QuotaPanic.

### 9.2. Nguyên tắc đột biến POP
Tuyệt đối không thay đổi trực tiếp trường context từ bên ngoài, ngoại trừ:
- bên trong `@process` được cấp quyền qua `outputs=[...]`;
- giai đoạn khởi tạo ban đầu qua khối an toàn `with engine.edit(): ...`.

### 9.3. Context Domain Aliasing (`ctx.domain`)
Luôn truy xuất domain context qua `ctx.domain`; không gọi trực tiếp `ctx.domain_ctx` (tương thích chéo Base SDK).

### 9.4. Quy ước đặt tên signals (`sig_`)
Tín hiệu điều khiển trạng thái trong Flux YAML phải có tiền tố `sig_`
(vd `sig_episode_counter`, `sig_experiment_active_idx`, `sig_sleep_step`).

### 9.5. Chu kỳ suy giảm khám phá
`current_exploration_rate` chỉ decay **1 lần duy nhất sau mỗi episode** (process
`decay_exploration_all_agents`), không decay trong từng step.

### 9.6. Ghi log chuẩn hoá
Không dùng `print()` tùy tiện trong process. Luôn dùng helper:
```python
from src.logger import log, log_error
log(ctx, "info", "Thông điệp mô phỏng")
```

### 9.7. Delta Return Pattern (INC-030)
Khi viết/sửa `@process`, ưu tiên trả delta nhỏ gọn thay vì clone và trả toàn bộ dictionary.

### 9.8. Write-path an toàn (INC-032)
`engine.edit()` phải đọc version **trước** `yield`. Bất kỳ thay đổi write-path nào cũng phải kèm test
hồi quy chứng minh write được commit (Python side + Rust Core side).

---

## 10. Build & Execution Commands

```bash
# 1. Cài đặt dependencies (yêu cầu link tới local theus)
pip install -r requirements.txt

# 2. Chạy thử nghiệm đầy đủ (Complex Maze V2 - 5000 episodes)
python run_experiments.py

# 3. Chạy thử nghiệm nhanh (Sanity Check - khuyến nghị khi verify code)
python run_experiments.py --config experiments_sanity.json --max-episodes 10

# 4. Tiếp tục huấn luyện từ checkpoint
python run_experiments.py --config experiments_sanity.json --resume results/MyExp_checkpoints/checkpoint_ep_700 --start-episode 700

# 5. Chạy ở chế độ Headless (Silent, ghi log vào logs/audit.log)
python run_experiments.py --config experiments_sanity.json --headless

# 6. Dashboard
python -m uvicorn src.dashboard.server:socket_app --reload --host 0.0.0.0 --port 8000
cd dashboard && npm run dev

# 7. SDD CI checks (bắt buộc trước khi kết luận PASS)
bash scripts/ci/check_sdd_v3_state.sh
bash scripts/ci/check_process_standards.sh
pytest -q
```

> Trong môi trường không có `python` trên PATH, dùng `.venv/bin/python`.

---

## 11. AI Agent Handoff Protocol

> [!NOTE]
> **Hướng dẫn cho AI session sắp kết thúc:**
>
> 1. Cập nhật **`HANDOFF.yaml`** (canonical):
>    - `current_state`: date, last_agent, session_goal, status.
>    - `priorities`: đánh dấu tiến độ, thêm việc tiếp theo.
>    - `next_allowed_action`: process/run/preconditions/forbidden.
> 2. Cập nhật **`PROJECT_STATE.yaml`**:
>    - `cycle.*` (process/run/status) nếu có thay đổi.
>    - `ocap`, `feedback`, `implementation`, `updated_at`.
> 3. Không tạo `HANDOFF.md`. Không sửa ngược hồ sơ chu kỳ đã đóng G9.

---

## 12. Read Before Going Deep

| Tài liệu | Mô tả |
|---|---|
| [README.md](README.md) | Tổng quan nghiên cứu SNN-RL Hybrid, Neural Darwinism, Sleep Consolidation |
| [Documents/Incidents/INC-032_EngineEdit_Silent_Rollback.md](Documents/Incidents/INC-032_EngineEdit_Silent_Rollback.md) | **Đọc trước khi tin bất kỳ metrics nào**: `engine.edit()` rollback mọi write |
| [Documents/Incidents/INC-031_ContextDomainAlias_EpisodeCounter_Freeze.md](Documents/Incidents/INC-031_ContextDomainAlias_EpisodeCounter_Freeze.md) | Domain alias & episode counter freeze |
| [Governance/QGP/QA_GATE_PROTOCOL.md](Governance/QGP/QA_GATE_PROTOCOL.md) | QGP core: 9 gate, 16 dimension, verdict/severity, stop conditions |
| [Governance/QGP/PROFILES/emotional-agent.yaml](Governance/QGP/PROFILES/emotional-agent.yaml) | Profile T2, tech stack, agent identity, evidence policy |
| [Governance/QGP/DOMAIN_PACKS/snn-rl-research.md](Governance/QGP/DOMAIN_PACKS/snn-rl-research.md) | Invariant miền SNN-RL + gate mapping |
| [Documents/Approvals/SDD-PORT-2026-001.yaml](Documents/Approvals/SDD-PORT-2026-001.yaml) | Hồ sơ port SDD v3.1.1 |
| [specs/multi_agent_audit.yaml](specs/multi_agent_audit.yaml) | Đặc tả kiểm toán SNN/RL/Revolution |
| [experiments.json](experiments.json) | Bộ tham số chuẩn của thí nghiệm Complex Maze |
| [../theus/AGENTS.md](../theus/AGENTS.md) | Giao thức và quy tắc kiến trúc của Theus Core |
