---
id: ADR-007
artifact_type: ADR
cycle: SDD-2026-001
run_id: RUN-SDD-2026-001-P04-001
status: Proposed
revision: 2
created_at: '2026-12-14T22:02:41+07:00'
revised_at: '2026-12-14T22:38:12+07:00'
revision_note: 'R3.1 (trước P05): bổ sung RC-13 (read engine.state trong write block), O-7 và conflict case tương ứng; không đổi D-1..D-7.'
author_executor: cmdcode-agent-fb93be41
session_id: fb93be41-1045-4e7c-b0bd-9cf0ce853280
change_class: bugfix
change_severity: critical
risk_tier: T2
source_requirements:
  - REQ-CORE-2026-001 (baseline G1, sha256 170217b266e009cc09672bd2870ef7e88120df19dcb05c208142894bc900dbf1)
  - AMEND-EA-METRIC-SEMANTICS-2026-001 (sha256 b67e5173266e4252027483274a1ac01f244c634c76bf55dd28e9fead4ae96ec3)
source_incident: INC-032 (sha256 83eb22714599464aa298827182886475d096c53be64e9640c8ff3c08bda04690)
supersedes: null
---

# ADR-007: Phục hồi write-path `TheusEngine.edit()` và vòng đời metrics

> **Trạng thái:** `Proposed` — sẵn sàng cho `P05-ADR-REVIEW`, sau đó `P06-G2`.
> **G2 KHÔNG cấp quyền code.** Cổng duy nhất cấp quyền triển khai là `G7/APR` (`P21-G7`).
> ADR này **không** thay đổi scope/AC đã ký tại G1; mọi quyết định dưới đây chỉ chọn hướng kiến trúc
> trong phạm vi `REQ-CORE-2026-001` §4.1.

---

## 1. Context

### 1.1. Vấn đề

`TheusEngine.edit()` (`../theus/theus/engine.py:1395`) đọc `self.state.version` **sau** `yield`.
Property `self.state` (`engine.py:435-460`) là read-path có side effect `_sync_registry_from_core()`,
nên mọi thay đổi chưa commit bị rehydrate về snapshot cũ rồi chính snapshot đó được
`compare_and_swap` trở lại Rust Core. Version vẫn tăng ⇒ rollback im lặng (INC-032).

Hệ quả quan sát được (tái xác minh trong run này, `2026-12-14T21:56`):

| Bằng chứng | Quan sát |
|---|---|
| `results/Optimization_Sanity_Check/metrics.jsonl` | 65 dòng / 60 episode unique; episode `{0,1,2,3,4}` trùng |
| 5 dòng cuối `(episode, avg_reward, avg_wall_hit_count)` | `(0,0.0,86) (1,0.0,74) (2,0.0,40) (3,0.0,44) (4,0.0,33)` |
| `neural_loss` / `neural_loss_avg` / `avg_q_predicted` | vắng mặt ở cả 65 dòng |
| `experiment_id` trong record | vắng mặt 65/65 (đúng finding F-01, C-01) |
| `../theus` `engine.edit()` | vẫn `current_ver = self.state.version` sau `yield`; working tree `M theus/engine.py` (INC-031 Fix C, không chạm `edit()`) |

### 1.2. Kiến trúc liên quan (hiện trạng)

- **Hai nửa state:** Rust Core (versioned, CAS) + Python Context (dataclass sống). `engine.edit()` là
  Safe Zone duy nhất ngoài `@process outputs` để ghi context (EA-POP-WRITE).
- **6 call-site** `engine.edit()` trong `src/agents/rl_agent.py` (93, 144, 158, 225, 298, 326); dòng 326
  là nơi ghi `previous_observation` / `current_observation` / `last_reward` — tín hiệu học.
- **Agent Pipeline** (`src/processes/agent_step_pipeline.py`) chạy vòng lặp vi mô bằng Python, trả
  `master_delta`; nó nằm trong macro-process của episode (V3_AGENT_PIPELINE §2).
- **Bypass POP hiện hữu:** `rl_agent._apply(delta)` gọi `setattr(self.domain_ctx, k, v)` trực tiếp ngoài
  `@process outputs` / `engine.edit()`; `combine_rewards()` cũng direct-mutate như "standalone use".
- **Aggregate:** `p_aggregate_results` khai báo `outputs=['domain']` nhưng trả `{'domain.experiments': ...}`
  ⇒ Theus gán nguyên dict vào `domain`, không commit `domain.experiments` (E9).
- **Metrics writer:** `src/utils/logger.py::ExperimentLogger.log_episode` mở `metrics.jsonl` mode `'a'`
  mỗi episode; không có khái niệm run, không rotate; dedupe chỉ trong `metrics_history` RAM
  (`p_log_metrics`), nên bản ghi trên đĩa từ run trước không được thấy.
- **Dashboard:** `src/dashboard/server.py::resolve_metrics_path()` chọn `results/**/metrics.jsonl` mới
  nhất theo `mtime`. Bất kỳ thay đổi đường dẫn/tên file phải giữ contract này (D07/D15).

### 1.3. Ràng buộc (không thương lượng)

| ID | Ràng buộc | Nguồn |
|---|---|---|
| C-1 | `edit()` MUST lấy `self._core.state.version` **trước** `yield`; CẤM property `self.state` sau `yield` | EA-ENGINE-EDIT, REQ §9.1 |
| C-2 | Chỉ `@process outputs` hoặc `engine.edit()` được mutate context | EA-POP-WRITE |
| C-3 | Tensor/model/buffer lớn MUST có tiền tố `heavy_` | EA-HEAVY-PREFIX |
| C-4 | `@process` MUST trả delta, không trả full domain dict | EA-DELTA-RETURN |
| C-5 | Metric MUST không lấy từ giá trị mặc định/rollback; proxy học là `neural_loss`/`neural_loss_avg`/`avg_q_predicted` (không dùng `debug_q_table_size`) | EA-METRIC-SEMANTICS **qua AMD-01/AMD-02** |
| C-6 | `metrics.jsonl` append-only theo run; không trùng episode; không hard-delete dữ liệu đã công bố | EA-METRICS-APPEND, I-EA-D02-1/2/4 |
| C-7 | Không sửa tại chỗ baseline đã duyệt (`REQ`/`GATE`/`AMEND`) | AGENTS.md §1.2 |
| C-8 | Không cấp quyền code; không đổi scope/AC G1; không tự kết luận rủi ro thay SFMECA | P04 PROCESS_STANDARD P2/P4, `G2` |
| C-9 | Thay đổi `../theus/` chỉ hợp lệ nếu APR G7 liệt kê path + SHA baseline | NFR-05, `P22` input binding |
| C-10 | Không fake/placeholder git SHA; bằng chứng tái lập trên một Candidate SHA | AGENTS.md stop condition #9 |

### 1.4. Giả định

| ID | Giả định | Hệ quả nếu sai |
|---|---|---|
| A-1 | Engine đang chạy là editable install `../theus` (3.0.27), không phải wheel khác | Patch upstream vô hiệu; phải kiểm `theus.__file__` ở P22 |
| A-2 | Sửa INC-031 Fix C trong `../theus/theus/engine.py` là một phần môi trường, phải nằm trong Candidate SHA | Candidate SHA không tái lập được write-path đang đo |
| A-3 | Kết quả `metrics.jsonl` hiện tại là artefact của engine buggy, không phải baseline khoa học | Kết luận khoa học sai (D11) |
| A-4 | `neural_loss` chỉ xuất hiện khi backprop chạy; vắng mặt là triệu chứng | Bỏ sót lỗi im lặng |
| A-5 | Repo chạy đơn tiến trình (1 experiment/runner tại một thời điểm) | Cần cơ chế khoá/append đồng thời (D03) |
| A-6 | Dashboard đọc file live qua `resolve_metrics_path()`, không cần API mới | Rotate/rename làm vỡ hiển thị (D15) |

### 1.5. Câu hỏi phải quyết (từ REQ §9.3)

| ID | Câu hỏi | Quyết định tại |
|---|---|---|
| Q1 | Upstream patch `../theus` hay shim cục bộ? | §3.1 (D-1) |
| Q2 | Chặn trùng metrics ở writer, reader hay cả hai? | §3.2 (D-2) |
| Q4 | `_apply(delta)` có sửa trong chu kỳ này? | §3.3 (D-3) |
| Q5 | 60 episode cũ xử lý thế nào (D02-4)? | §3.4 (D-4) |
| Q6 | Candidate SHA sạch (C-04) tạo thế nào? | §3.6 (D-6) |
| Q3 | Thay AC q_table bằng `neural_loss`/`avg_q_predicted` | **Đã chốt tại G1** (C-02/AMEND); ADR chỉ tuân thủ |

---

## 2. Decision Drivers

| ID | Driver | Nguồn | Trọng số |
|---|---|---|---|
| DD-1 | Sửa đúng nguyên nhân gốc, không che lỗi (silent failure là lỗi hạng nhất) | D05/D06, INC-032 | Cao nhất |
| DD-2 | Một nguồn sự thật cho write-path; không hai bản cài đặt song song | D05/D13 | Cao |
| DD-3 | Truy vết & tái lập: mọi bằng chứng trên một SHA, scope khớp APR | D14, AC-06 | Cao |
| DD-4 | Không mất dữ liệu đã công bố; metrics xác định theo run | D02, I-EA-D02-4 | Cao |
| DD-5 | Không regress hiệu năng commit (O(N²), CAS theo step) | D08, NFR-02 | Trung bình |
| DD-6 | Giữ tương thích dashboard đọc `metrics.jsonl` | D07/D15 | Trung bình |
| DD-7 | Chi phí review cross-repo chấp nhận được trong T2 | Profile, NFR-05 | Trung bình |

---

## 3. Options & Comparison

### 3.1. D-1 — Vị trí sửa `engine.edit()` (Q1)

| | Phương án A: chỉ upstream patch | Phương án B: chỉ shim cục bộ | **Phương án C (chọn): upstream patch + contract test hai phía + chẩn đoán fail-fast** | Phương án D: patch + shim vĩnh viễn |
|---|---|---|---|---|
| Sửa gốc | Có | Không | **Có** | Có |
| Phạm vi ảnh hưởng | Mọi project dùng Theus | Chỉ repo này | **Mọi project + CI repo này bắt regression** | Mọi project + repo này |
| Nguy cơ hai nguồn sự thật | Không | Cao | **Không** | Cao (shim che patch) |
| Phát hiện regression silent (D06) | Chỉ khi upstream có test | Chỉ ở repo này | **Hai phía** | Bị shim che |
| Chi phí review cross-repo | 1 lần | 0 | **1 lần + 1 test** | 1 lần + bảo trì shim |
| Rollback | Revert 1 commit upstream | Xoá shim | **Revert patch; test đỏ ngay** | Revert cả hai |

**Chọn C.** Lý do chọn: sửa tại nguồn (DD-1, DD-2) nhưng không tin vào "sửa rồi là xong" — `AC-01` yêu cầu
assert **cả Python side và Rust Core side**, nên contract test phải sống trong CI của repo này
(NFR-07), và một test tương ứng ở upstream để bảo vệ project khác (D-7).
Lý do loại A: nếu upstream bị revert/regress, repo này không có lưới an toàn — đúng loại silent
failure mà INC-032 đang phạt. Lý do loại B: chỉ vá một consumer, các project khác vẫn hỏng; shim phải
tự tái lập logic version-capture nên dễ lệch contract. Lý do loại D: hai lần triển khai cùng một hành
vi, shim sẽ che mất regression upstream và tạo lock-in không cần thiết.

**Hướng kỹ thuật (ràng buộc cho P16, không phải code):**
1. Capture version thuần `self._core.state.version` **trước** `yield`.
2. Sau `yield`, dựng `updates` mà không chạm property `state`.
3. `compare_and_swap(current_ver, updates)`; nếu CAS thất bại/version đã tiến ⇒ theo D-5 (§3.5), **không**
   commit cũ và **không** im lặng.
4. `edit()` không được `except: pass`; mọi ngoại lệ sync phải quan sát được.
5. **Bẫy còn lại (RC-13):** patch không ngăn được code người dùng đọc `engine.state` **bên trong** write
   block — lần đọc đó rehydrate context về core, xoá write trước đó, rồi CAS vẫn "thành công". Phải có
   phòng vệ tường minh (cờ "đang trong write block" để `state` cảnh báo/raise, hoặc lint + test grep);
   không được để im lặng. Hình thức cụ thể thuộc `P16` (O-7).

### 3.2. D-2 — Chặn trùng metrics (Q2)

| | A: chỉ reader dedupe | B: chỉ writer rotate | **C (chọn): writer rotate + reader dedupe phòng vệ** | D: truncate khi init |
|---|---|---|---|---|
| Không trùng episode trong run mới | Không (file vẫn bẩn) | Có | **Có** | Có |
| Bảo toàn dữ liệu cũ (D02-4) | Có | Có | **Có** | **Không (loại)** |
| Reader legacy/combined file | Có | Không | **Có** | Không |
| Tương thích dashboard (`metrics.jsonl`) | Có | Có (nếu giữ tên) | **Có** | Có |
| Chi phí | Thấp | Trung bình | **Trung bình** | Thấp nhưng phá dữ liệu |

**Chọn C**, với phân vai rõ: **writer là biện pháp chính, reader là phòng vệ**.
- Writer: khi bắt đầu một **run mới** (không phải resume), `metrics.jsonl` hiện có được **di chuyển**
  sang `results/<experiment>/metrics_archive/<run_id>.jsonl` + `archive_manifest.json`
  (sha256, số dòng, lý do, thời điểm). Tên live vẫn là `metrics.jsonl` để giữ contract dashboard.
- Resume cùng run: **append** vào file của run đó, không rotate (I-EA-D02-3).
- Reader/aggregate: dedupe theo `(experiment_id, episode)` giữ bản ghi **mới nhất theo timestamp**,
  **đếm và log** số dòng bị che (`shadowed_rows`) — không xoá, không im lặng.
- Mỗi record mang `experiment_id` (C-01) + `episode`; `run_id` nằm ở `archive_manifest.json`/run
  metadata, không thêm vào từng dòng (tránh schema churn ngoài phạm vi C-01).

Lý do loại A: file vẫn tích luỹ qua run, vi phạm I-EA-D02-1 và khiến mọi consumer ngoài aggregate phải
tự dedupe. Lý do loại D: hard-delete dữ liệu đã công bố, vi phạm C-6. Lý do chọn C thay vì B: dữ liệu
lịch sử (65 dòng đã trộn) vẫn cần reader phòng vệ cho tới khi archive xong.

### 3.3. D-3 — Xử lý `_apply(delta)` (Q4)

| | A: defer, tách incident | B: bọc mỗi `setattr` trong `engine.edit()` | **C (chọn): single-writer — delta trả về process, commit qua outputs/`edit()` một lần** |
|---|---|---|---|
| FR-01 (persist) | Không đảm bảo | Có (nhưng N lần CAS) | **Có** |
| FR-02 (chuỗi học) | Phụ thuộc timing commit ngoài | Có | **Có** |
| EA-POP-WRITE | Vi phạm | Vẫn vi phạm khai báo outputs | **Tuân thủ** |
| D08 (CAS theo step) | — | 2–3 commit/step | **1 commit/step** |
| Truy vết audit | Không | Một phần | **Đầy đủ** |

**Chọn C, phạm vi tối thiểu.** Chỉ đụng `src/agents/rl_agent.py` (caller) + khai báo outputs tương ứng,
không thiết kế lại toàn pipeline. Cụ thể ở mức kiến trúc: `combine_rewards`/`update_q_learning` là hàm
thuần trả delta; delta được **trả lên** ranh giới process (hoặc commit một lần trong `engine.edit()`),
không `setattr` rải rác. Bỏ direct-mutate "standalone use" trong `combine_rewards` hoặc giữ nó sau một
cờ tường minh cho test — việc chọn hình thức thuộc `P16-CODE-DESIGN`.

Ranh giới scope: nếu `P10-SPEC` chứng minh trường nào là **ephemeral** (không cần persist), trường đó
vẫn phải ghi qua cơ chế khai báo — không miễn trừ EA-POP-WRITE. Nếu phát sinh nhu cầu ngoài
`rl_agent.py`, mở incident riêng thay vì mở rộng run này.

### 3.4. D-4 — Sửa output contract của `p_aggregate_results` (FR-04)

| | A: chỉ đổi `outputs=['domain.experiments']` | **B (chọn): đổi outputs + trả delta list mới** | C: thiết kế lại aggregate thành nhiều process |
|---|---|---|---|
| Postcondition `domain.experiments` | Chưa chắc (vẫn mutate tại chỗ) | **Có** | Có |
| EA-DELTA-RETURN | Không | **Có** | Có |
| Rủi ro | Key rác/commit sai miền | Thấp | Cao (scope) |

**Chọn B**: `outputs=['domain.experiments']` và trả `{'domain.experiments': new_list}` (list mới, không
mutate `exp_def.aggregated_data`). Lý do loại A: giữ nguyên mutation tại chỗ thì kết quả phụ thuộc
object identity và vẫn có thể không commit. Lý do loại C: vượt scope `REQ §4.1`.

### 3.5. D-5 — Ngữ nghĩa lỗi của `edit()` (FR-07)

| | A: giữ im lặng (status quo) | B: log + nuốt lỗi | **C (chọn): log có cấu trúc + raise lỗi typed** | D: `assert` trong code |
|---|---|---|---|---|
| D06 silent failure | Vi phạm | Một phần | **Đạt** | Không (bị tắt với `-O`) |
| Tác động vận hành | — | Khó phát hiện | **Fail-fast, có thể dừng run** | Không ổn định |

**Chọn C**: log (qua `src/logger.py`, không `print`) rồi raise một lỗi typed (ví dụ
`EngineEditCommitError`) khi CAS/sync thất bại. Hệ quả vận hành được chấp nhận: một episode lỗi rõ ràng
tốt hơn 5.000 episode học trên dữ liệu rollback. Cơ chế "best-effort" chỉ được phép qua tham số tường
minh của caller và phải được test (AC-07).

### 3.6. D-6 — Chiến lược Candidate SHA (Q6, C-04)

| | A: commit toàn bộ working tree | **B (chọn): nhánh sạch từ HEAD, commit đúng scope APR** | C: dùng dirty tree |
|---|---|---|---|
| Tái lập (AC-06) | Có nhưng lẫn scope | **Có, scope đúng** | **Không (loại)** |
| Scope creep | Cao (gồm `theus_framework/**` bị xoá, INC-030, INC-031) | **Không** | Cao |

**Chọn B**, thực thi tại `P22-IMPLEMENT` (không phải P04):
1. Trước P22, đưa các thay đổi **ngoài scope** (INC-030 Lever 1, INC-031 Fix A/D, `theus_framework/**`
   deletion, `brain_biopsy` fix) vào commit/PR riêng có chủ đích — không trộn vào candidate.
2. Candidate = commit(s) từ HEAD sạch, chỉ chứa file trong `APR.approved_scope.allowed` (kể cả
   `../theus/theus/engine.py` nếu APR liệt kê).
3. ADR **không** quyết nội dung commit nào thuộc scope — đó là `TASK` + `APR` tại G7.

### 3.7. D-7 — Vị trí & quyền sở hữu regression test (FR-06, NFR-07)

| | A: chỉ test ở emotional-agent | B: chỉ test upstream | **C (chọn): cả hai, khác mục đích** |
|---|---|---|---|
| Bảo vệ consumer | Có | Không | **Có** |
| Bảo vệ upstream | Không | Có | **Có** |
| Chạy được offline `.venv`, `--retries=0` | Có | Có | **Có** |

**Chọn C**: `tests/test_engine_edit_contract.py` ở repo này assert **hai phía** (Python + `core.state.data`)
trên engine thật; upstream có unit test tương ứng cho `edit()` (đưa vào APR scope nếu sửa upstream).
Không dùng mock che ranh giới engine/context (D12).

---

## 4. Quyết định (tóm tắt)

| ID | Quyết định | REQ |
|---|---|---|
| D-1 | Patch upstream `edit()` + contract test hai phía + chẩn đoán fail-fast; **không** shim vĩnh viễn | FR-01, FR-02, AC-01 |
| D-2 | Writer rotate (archive) + reader dedupe phòng vệ; `metrics.jsonl` vẫn là tên live | FR-05, AC-03, NFR-04 |
| D-3 | Single-writer: bỏ `setattr` bypass, delta trả về ranh giới process/`engine.edit()` | FR-01, FR-02, EA-POP-WRITE |
| D-4 | `p_aggregate_results` khai báo `domain.experiments` + trả delta list mới | FR-04, AC-04 |
| D-5 | `edit()` log + raise lỗi typed khi sync/CAS thất bại | FR-07, AC-07 |
| D-6 | Candidate SHA sạch, scope = APR; tách thay đổi ngoài scope trước P22 | AC-06, C-04 |
| D-7 | Regression test ở cả hai repo, không mock ranh giới engine | FR-06, NFR-07, AC-05 |

**Change class:** `bugfix` (CHANGE_CLASS_MATRIX: bắt buộc regression test, extra dimension D12).
Chu kỳ hiện chạy chuỗi đầy đủ `G1→G9` (superset của mức tối thiểu), không dùng delta review để né
review độc lập. Chạm write-path/CAS ⇒ bổ sung trọng tâm `D03/D05/D06/D08` ngoài D12.

---

## 5. Thiết kế kiến trúc (mức ADR)

### 5.1. Hợp đồng write-path

```
read-path:    engine.state            → có side effect sync; chỉ dùng để ĐỌC
write-path:   engine.edit()           → capture version TRƯỚC yield; CAS sau yield
              @process(outputs=[...]) → commit delta declared
cấm:          bất kỳ ghi nào không đi qua hai đường trên (EA-POP-WRITE)
```

Bất biến kiểm chứng được: **sau** `with engine.edit(): ctx.x = v`, đọc lại phải thấy `v` ở cả
`self._context` (Python) và `core.state.data[...]` (Rust). Version tăng đúng 1 (hoặc theo CAS thành công).

### 5.2. Phân tầng trách nhiệm sau khi sửa

| Tầng | Trách nhiệm | Không được làm |
|---|---|---|
| Rust Core | CAS/version, tính nguyên tử | Không "đoán" write bị mất |
| `TheusEngine.edit()` | capture version, commit, báo lỗi | Không đọc `self.state` trong write-path; không nuốt lỗi |
| `@process` | khai báo inputs/outputs, trả delta tối thiểu | Không trả full domain dict; không mutate ngoài outputs |
| `RLAgent` | gọi engine qua đúng API, giữ delta | Không `setattr(domain_ctx, ...)` trực tiếp |
| Metrics logger | append theo run, rotate có manifest | Không truncate dữ liệu đã công bố |

### 5.3. Vòng đời metrics (D02)

```
results/<experiment_id>/
  metrics.jsonl                     # run hiện tại (live, append-only)
  run_manifest.json                 # run_id, experiment_id, started_at, resume_of, config_hash
  metrics_archive/
    <run_id>.jsonl                  # run đã đóng/mới bị thay thế
    archive_manifest.json           # sha256, rows, reason, archived_at (append-only)
```

| Sự kiện | Hành vi |
|---|---|
| Bắt đầu run mới (không resume) | move `metrics.jsonl` → `metrics_archive/<run_id>.jsonl`; tạo manifest; tạo file live rỗng |
| Resume cùng run | append tiếp file hiện tại; **không** rotate |
| Ghi episode | append 1 dòng `{experiment_id, episode, timestamp, metrics}`; từ chối nếu episode đã có **trong run hiện tại** (D01) |
| Aggregate | dedupe `(experiment_id, episode)` giữ mới nhất; log `shadowed_rows`; ghi `provenance` |
| Dữ liệu legacy (65 dòng, 60 unique) | archive nguyên trạng + manifest đánh dấu `quality: invalid_inc032`, không xoá |
| Dashboard | vẫn đọc `metrics.jsonl` live; archive không cạnh tranh `mtime` với file live |

### 5.4. D01 — Mô hình định danh

| Thực thể | Định danh | Không dùng |
|---|---|---|
| Run | `run_id` (manifest, `RUN-*`/run UUID) | mtime file, thứ tự append |
| Metrics record | `(experiment_id, episode_index)` **trong phạm vi run** | `sig_episode_counter`, `total_episodes` |
| Checkpoint | `checkpoint_ep_<N>` + `experiment_id` + `run_id` | thư mục mới nhất |
| Aggregate result | `experiment_id` + `run_id` provenance | “file gần nhất” |

Quy tắc: không suy ra run bằng `mtime` (I-EA-D01-2). Resume không tái sử dụng episode index
(I-EA-D01-1). `agent_id` không tái sử dụng sau revolution (I-EA-D01-3, ngoài scope chu kỳ này nhưng
không được vi phạm bởi fix).

### 5.5. D02 — Bảng vòng đời

| Giai đoạn | Chính sách |
|---|---|
| Write | 1 dòng JSONL / episode / run; có `experiment_id`, `episode`, timestamp, metric đủ nghĩa |
| Read/aggregate | dedupe theo `(experiment_id, episode)`, giữ mới nhất; log số dòng bị che |
| Archive | move + manifest + sha256; append-only manifest |
| Retention | không hard-delete; loại bỏ phải `superseded` + lý do |
| Resume | append cùng run; không tạo lại episode 0 |
| Log | `logs/audit.log` không chứa secret (NFR-01) |

---

## 6. Hệ quả

### 6.1. Tích cực
- Write-path có một nguồn sự thật; regression silent bị bắt bởi test hai phía (AC-01/07).
- Tín hiệu học (`avg_reward`, `neural_loss`, `avg_q_predicted`) trở thành bằng chứng đo được (AC-02).
- Metrics xác định theo run; aggregate không "No data", không đếm trùng (AC-03/04).
- Candidate SHA sạch ⇒ P23/P25 tái lập được (AC-06).

### 6.2. Tiêu cực / đánh đổi
- Cross-repo patch kéo theo review + APR phạm vi `../theus` (chi phí quản trị).
- `edit()` raise lỗi có thể làm dừng run dài; cần runbook/khuyến nghị (D07).
- Rotate tạo thêm file + manifest; archive cần kiểm sha để không mất mát.
- Reader dedupe che dữ liệu trùng ⇒ phải log `shadowed_rows` để không tạo silent drop mới.

### 6.3. Lock-in
- `metrics.jsonl` giữ tên live là contract với dashboard ⇒ đổi layout sau này phải qua ADR/deprecation.
- `edit()` strict mặc định ⇒ caller muốn best-effort phải khai báo tường minh (API surface nhỏ, có test).

### 6.4. Migration
1. Patch upstream + test (P22 theo APR).
2. Thêm `experiment_id` vào writer (C-01) + dedupe reader.
3. Rotate + archive legacy 65 dòng với manifest `invalid_inc032`.
4. Sửa aggregate outputs + delta.
5. Re-run sanity, đối chiếu AC-02/03/04; lưu bằng chứng `Documents/QA/evidence/SDD-2026-001/`.

### 6.5. Rollback
- Upstream patch: revert commit; contract test đỏ ngay (không im lặng).
- Metrics: archive giữ nguyên dữ liệu; rollback = trỏ lại file archive (không xoá gì).
- Aggregate: revert 1 process, không ảnh hưởng dữ liệu trên đĩa.
- Toàn bộ: Candidate SHA + diff cho phép revert về base; không có migration phá huỷ.

---

## 7. Phân tích 4 nhóm tình huống (cấp kiến trúc)

### 7.1. Happy Path
Fresh sanity run 5 episode trên engine đã vá: mỗi `edit()` persist hai phía; `avg_reward != 0` khi có
wall/step penalty; `neural_loss` hữu hạn xuất hiện; `metrics.jsonl` có đúng 5 dòng, `experiment_id` +
episode `0..4`; aggregate trả `domain.experiments` có `aggregated_data` 5 phần tử; dashboard đọc live file.

### 7.2. Related Path
- **Resume** từ `checkpoint_ep_N`: append cùng run, không rotate, không tạo lại episode 0; metric liền
  mạch với run gốc.
- **Hai experiment khác `experiment_id`**: ghi song song/khác thư mục không va chạm episode (D01).
- **Aggregate đa run**: dedupe theo `(experiment_id, episode)`; provenance ghi rõ file/run.
- **Dashboard** khởi động lại: `resolve_metrics_path()` vẫn chọn live file, không chọn archive cũ.

### 7.3. Edge Cases
- `engine.edit()` khi `_core` chưa tồn tại (mock/standalone): không được crash im lặng; hành vi phải
  được định nghĩa + test.
- Episode đầu tiên: `previous_observation is None`, `last_action < 0` ⇒ `update_q_learning` trả
  `td_error=0` (không tính loss) — hợp lệ, **không** được tạo `neural_loss` giả.
- Training không chạy (net/opt None): metric phải phản ánh "không có loss", không ghi 0 giả.
- File metrics chưa tồn tại / thư mục archive chưa có / manifest thiếu: tạo mới idempotent.
- Legacy file 65 dòng: archive + đánh dấu invalid; aggregate không trộn vào run mới.
- Checkpoint cũ không có `run_id`: manifest được backfill `legacy` (không sửa checkpoint).
- CAS version đã tiến giữa capture và commit: phát hiện và báo lỗi (D-5), không ghi đè cũ.

### 7.4. Conflict Cases
- **Hai writer đồng thời** (A-5 bị vi phạm): CAS phải thất bại một bên và báo lỗi; không lost update (D03).
- **Dữ liệu trùng episode nhưng metric khác nhau** trong cùng run: giữ bản mới nhất theo timestamp,
  tăng `shadowed_rows`, ghi cảnh báo; nếu cần so sánh khoa học → archive cả hai, không xoá.
- **Patch upstream bị revert** trong khi repo này đã fix: contract test đỏ ⇒ chặn release (không shim che).
- **APR không liệt kê `../theus`** nhưng thay đổi cần upstream: dừng, mở amendment APR; không tự mở rộng.
- **`engine.state` được đọc trong `with engine.edit()`**: context bị rehydrate giữa write block, write
  trước đó mất nhưng CAS vẫn "thành công" (RC-13). Phải phát hiện qua cờ/lint/test; không chấp nhận im lặng.
- **Rotate trong khi dashboard đang đọc** file live: move nguyên tử + tạo file mới; dashboard có thể đọc
  một lần lỗi ngắn — chấp nhận ở T2, ghi vào risk (D07).
- **`_apply` sửa một nửa** (chỉ bỏ setattr mà không trả delta): test persist phải đỏ, không cho pass.

---

## 8. Risk Candidates (đầu vào `P07-SFMECA`)

> P04 **không** kết luận mức rủi ro hay chấp nhận rủi ro. Danh sách dưới đây là *ứng viên* để
> `P07-SFMECA` chấm RPN và `P09-G3` chấp nhận.

| ID | Rủi ro | Dimension | Vì sao đáng chấm | Hướng kiểm soát đề xuất |
|---|---|---|---|---|
| RC-01 | Rollback im lặng tái xuất (upstream revert/regress) | D05, D06 | Đã xảy ra thật (INC-032); thiệt hại toàn bộ kết quả | Contract test hai phía, fail-fast |
| RC-02 | Patch cross-repo lệch version/môi trường (wheel khác editable install) | D13, D16 | A-1 sai ⇒ test pass giả | Kiểm `theus.__file__` + version trong test/CI |
| RC-03 | CAS race/lost update khi writer đồng thời | D03 | A-5 chưa được bảo đảm bằng khoá | Test concurrency; CAS failure phải raise |
| RC-04 | Rotate/archive làm vỡ dashboard | D07, D15 | `resolve_metrics_path` dựa mtime | Giữ tên live; test resolver |
| RC-05 | Dedupe che mất dòng hợp lệ (silent drop mới) | D02, D11 | Đổi silent rollback lấy silent dedupe | Log `shadowed_rows`; test 2 dòng khác run |
| RC-06 | Fix một nửa: `edit()` đã vá nhưng `_apply` vẫn bypass | D04, D06 | Tạo ảo giác đã sửa, metric vẫn sai | Test persist sau step; xoá setattr |
| RC-07 | Raise trong `edit()` làm dừng run dài | D06, D07 | Vận hành research chạy hàng nghìn episode | Runbook; thông báo rõ; test đường lỗi |
| RC-08 | Regression hiệu năng do commit/verify bổ sung | D08 | NFR-02, INC-030 | Đo commit latency trước/sau, 1 commit/step |
| RC-09 | Candidate SHA lẫn thay đổi ngoài scope | D14, D13 | Working tree hiện bẩn (C-04) | D-6; diff ⊆ APR |
| RC-10 | Legacy 65 dòng bị hiểu là dữ liệu hợp lệ | D02, D11 | Kết luận khoa học sai | Archive + `quality: invalid_inc032` |
| RC-11 | `experiment_id` thêm vào record nhưng writer cũ không persist | D01 | C-01 nửa vời ⇒ D01 vẫn fail | Test record có trường; schema P10 |
| RC-12 | `metrics_history` RAM và file đĩa lệch nhau | D02 | Dedupe RAM không thấy file | Reader dedupe từ file, không chỉ RAM |
| RC-13 | `engine.state` bị đọc bên trong `with engine.edit()` ⇒ rehydrate giữa write block, write trước đó mất nhưng CAS vẫn thành công | D05, D06 | Patch D-1 chỉ bảo vệ bên trong `edit()`, không bảo vệ caller; lỗi cùng họ INC-032 và vẫn im lặng | Cờ "in write block" để `state` cảnh báo/raise, hoặc lint + test grep; tài liệu hoá read-path là read-only |

---

## 9. Truy vết REQ → quyết định

| REQ/AC | Nội dung | Quyết định ADR |
|---|---|---|
| FR-01 / AC-01 | Write qua POP persist hai phía | D-1, D-3 |
| FR-02 / AC-02 | Chuỗi học chạy, `neural_loss` hiện diện | D-1, D-3 (và AMD-01/02) |
| FR-03 / AC-02 | `avg_reward != 0` khi có wall/step penalty | D-1 (nguồn dữ liệu đúng), D-5 (không dùng giá trị rollback) |
| FR-04 / AC-04 | Aggregate đúng `domain.experiments` | D-4 |
| FR-05 / AC-03 | Không trùng episode trong run | D-2 (§5.3, §5.4) |
| FR-06 / AC-05 | Regression fail-before/pass-after | D-7 |
| FR-07 / AC-07 | Không nuốt lỗi sync | D-5 |
| NFR-02 | Không regress commit latency | D-3 (1 commit/step) |
| NFR-04 | Append-only, không hard-delete | D-2, D-4 |
| NFR-05 | Cross-repo theo APR | D-1, D-6 |
| NFR-06/07 | Test offline, hai phía | D-7 |
| AC-06 | Diff ⊆ APR scope | D-6 |
| §7.1 D01 | `experiment_id` + episode là định danh | §5.4 |
| §7.2 D02 | Vòng đời metrics | §5.3, §5.5 |

---

## 10. Ngoài phạm vi & việc mở

### 10.1. Ngoài phạm vi (không quyết trong ADR này)
- Dashboard UI/Next.js (HANDOFF P2); tối ưu process contract INC-030 (HANDOFF P3) trừ khi là regression
  trực tiếp; reward function/hyperparameter; refactor toàn pipeline; migration lịch sử ngoài archive.

### 10.2. Việc mở phải đóng trước gate tương ứng
| ID | Việc | Hạn |
|---|---|---|
| O-1 | Controlled revision `PROFILE` + `INC-032` theo AMD-01..AMD-04 (không in-place, hash mới) | Trước `P10-SPEC` |
| O-2 | Chốt wording FR-03/AC-02 (C-03) | `P10-SPEC` |
| O-3 | Candidate SHA sạch (C-04) theo D-6 | Trước `P22` |
| O-4 | APR liệt kê `../theus/theus/engine.py` + SHA baseline nếu chọn D-1 | `G7` |
| O-5 | Chấm RPN cho RC-01..RC-13 | `P07/P09-G3` |
| O-6 | Quyết định hình thức "best-effort" của `edit()` (tham số hay config) | `P16` |
| O-7 | Chọn hình thức phòng vệ RC-13 (cờ trong `edit()` vs lint/test) | `P16` |

---

## 11. Tiêu chí để P05 xác nhận (self-checklist, chưa phải verdict)

- [x] ≥ 2 phương án thực tế cho mỗi quyết định trọng yếu, có lý do chọn/loại.
- [x] 4 nhóm tình huống ở cấp kiến trúc, gồm failure/rollback/migration.
- [x] D01/D02 định danh + vòng đời; không dùng attribute mutable làm identity.
- [x] Risk candidates đủ để `P07-SFMECA` chấm (không tự kết luận rủi ro).
- [x] Truy vết từng quyết định về REQ/AC; không đổi scope G1.
- [x] Không có code/diff triển khai; không tuyên bố G2 là quyền code.
- [x] Tuân thủ `heavy_`, EA-POP-WRITE, EA-DELTA-RETURN, EA-METRIC-SEMANTICS (qua AMD).
- [ ] Reviewer độc lập `P05` xác nhận (chưa chạy).
