# TASK TEMPLATE — Emotional-Agent Implementation Task

> **Mã nhiệm vụ:** `TASK-<MODULE>-<NUM>` (Ví dụ: `TASK-ENGINE-005`)  
> **Trạng thái:** `draft` | `approved` | `in_progress` | `under_review` | `verified` | `closed`

---

## 1. Traceability Header

| Thành phần | Định danh bắt buộc | Mô tả |
| :--- | :--- | :--- |
| **Yêu cầu (Requirement)** | `REQ-...` | Requirement nguồn (hoặc `INC-...` nếu là remediation) |
| **Đặc tả (Specification)** | `SPEC-...` | Bản đặc tả hành vi học / hợp đồng process |
| **Quyết định kiến trúc (ADR)** | `ADR-...` | Quyết định thiết kế kỹ thuật liên quan |
| **Thiết kế mã (Code Design)** | `CODE-DESIGN-...` | Thiết kế module/hàm/process outputs |
| **Phê duyệt (Approval ID)** | `APR-...` | Mã chấp thuận từ Human Architect (G7) |
| **Unit Test Suite** | `UT-...` | Bộ unit test (đủ 4 classes) |
| **Integration Test Suite** | `IT-...` | Bộ integration test với engine thật (`REQUIRE_ENGINE=1`) |
| **Báo cáo xác minh** | `VERIFY-...` | Verification Report do tác nhân độc lập thực hiện |
| **Commit Git SHA** | `<git_sha>` | Candidate SHA khi hoàn thành (cả repo này và `../theus` nếu có) |

---

## 2. Implementation Manifest

```yaml
implementation_id: "IMP-EMOTIONAL-AGENT-YYYY-XXX"
status: "in_progress"  # draft | in_progress | verified | closed

agent:
  actor_id: "<actor_id>"
  session_id: "session-uuid"
  model: "<model/provider — không khóa cứng, chỉ cần khác actor review>"

inputs:
  requirement:
    id: "REQ-ENGINE-002"
    version: 1
    hash: "sha256:..."
  specification:
    id: "SPEC-ENGINE-EDIT-V1"
    version: 1
    hash: "sha256:..."
  adr:
    id: "ADR-001-ENGINE-EDIT-COMMIT"
    version: 1
    hash: "sha256:..."
  approval:
    id: "APR-EMOTIONAL-AGENT-2026-001"
    hash: "sha256:..."

outputs:
  git_commit: null  # Điền sau khi commit
  modified_files:
    - "../theus/theus/engine.py"
    - "tests/test_engine_edit_contract.py"
    - "src/agents/rl_agent.py"

verification:
  test_suite: "SUITE-ENGINE-EDIT"
  report: "VERIFY-ENGINE-005-V1"
```

---

## 3. Scope of Work (Phạm vi công việc)
### Được phép làm (In Scope):
- [ ] Triển khai/sửa hàm trong danh sách `outputs.modified_files` (kể cả `../theus/` nếu APR liệt kê).
- [ ] Ghi log qua `src/logger.py` (`log`, `log_error`).
- [ ] Viết test đủ 4 kịch bản: `happy`, `related`, `edge`, `conflict`.
- [ ] Thêm regression test fail-before / pass-after cho finding đã sửa.

### Tuyệt đối không được làm (Out of Scope / Restrictions):
- ⛔ Không mutate context ngoài `@process outputs` hoặc `with engine.edit()`.
- ⛔ Không gọi property `self.state` sau `yield` trong `engine.edit()` (INC-032).
- ⛔ Không `@process` trả full domain dict thay vì delta (INC-030).
- ⛔ Không đặt tensor/model/optimizer/buffer lớn vào context mà thiếu tiền tố `heavy_`.
- ⛔ Không sửa baseline đã duyệt/decode lại lịch sử `results/**/metrics.jsonl` đã công bố.
- ⛔ Không xóa hoặc sửa pass các test cũ đang fail mà không có chỉ đạo.

---

## 4. Test Matrix Checklist (Bắt buộc 4 Classes & Implementation File)

| Class | Mã Test Case | Implementation File (File Test:Hàm Test) | Trạng thái |
| :--- | :--- | :--- | :--- |
| **Happy Path** | `TC-...-HAPPY-001` | `tests/test_...py:test_..._happy` | `pending` |
| **Related Path** | `TC-...-RELATED-001` | `tests/test_...py:test_..._related` | `pending` |
| **Edge Cases** | `TC-...-EDGE-001` | `tests/test_...py:test_..._edge` | `pending` |
| **Conflict Cases** | `TC-...-CONFLICT-001` | `tests/test_...py:test_..._conflict` | `pending` |

---

## 5. Verification Sign-off (Ký duyệt xác minh độc lập)
- **Reviewer actor_id**: 
- **Verification Report Reference**: 
- **Sign-off Date**: 
- **Final Result**: `PASSED` / `REJECTED`
