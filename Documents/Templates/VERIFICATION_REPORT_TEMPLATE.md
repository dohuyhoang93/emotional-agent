# VERIFICATION REPORT — Emotional-Agent Independent Audit

> **Báo cáo số:** `VERIFY-<TASK_ID>-v<NUM>` (Ví dụ: `VERIFY-ENGINE-005-v1`)  
> **Nhiệm vụ được kiểm tra:** `TASK-...`  
> **Tác nhân thẩm định (Reviewer):** Agent độc lập — `session_id` riêng, `actor_id` khác executor, read-only  
> **Ngày thẩm định:** YYYY-MM-DD  
> **Candidate SHA:** `<git sha repo này>` (+ `<git sha ../theus>` nếu có thay đổi cross-repo)  
> **Kết luận cuối cùng:** `ACCEPTED` | `REJECTED` | `BLOCKED`

---

## 1. Nguyên Tắc Thẩm Định Bắt Buộc (Audit Principles)
> [!CAUTION]
> **Tác nhân review KHÔNG ĐƯỢC tin vào lời tự nhận của tác nhân lập trình.**
> Reviewer bắt buộc phải:
> 1. Trực tiếp đọc mã nguồn trên đúng Candidate SHA (`git diff`, file Python/tests, và `../theus` nếu trong scope APR).
> 2. Trực tiếp kiểm tra target của test case: hàm test có thực sự gọi đối tượng đích (`engine.edit`, `@process`, agent) hay chỉ gọi stub/mock vô nghĩa?
> 3. Trực tiếp chạy kiểm chứng trên engine thật (`.venv/bin/python`, `REQUIRE_ENGINE=1`) và đọc `results/**/metrics.jsonl` thực tế.
> 4. Kiểm tra đủ 4 Scenario Classes: Happy, Related, Edge, Conflict.

---

## 2. Đối Chiếu 4 Scenario Classes

| Class | Mã Test Case | Implementation File (File Test:Hàm Test) | Target Function thực tế | Kết quả đo lường (Actual vs Expected) | Đánh giá |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Happy** | `TC-...-HAPPY-001` | `tests/test_engine_edit_contract.py:test_edit_commits_after_yield` | `TheusEngine.edit` | Write được commit; version tăng 1 | VALID |
| **Related** | `TC-...-RELATED-001` | `tests/test_metrics_semantics.py:test_metric_line_fields` | `p_log_metrics` | `metrics.jsonl` có đủ trường, 1 dòng/episode | VALID |
| **Edge** | `TC-...-EDGE-001` | `tests/test_engine_edit_contract.py:test_edit_with_empty_delta` | `TheusEngine.edit` | Delta rỗng không làm hỏng version | VALID |
| **Conflict** | `TC-...-CONFLICT-001` | `tests/test_engine_cas.py:test_concurrent_edit_cas` | `TheusEngine.edit` | CAS từ chối version lệch, không lost update | VALID |

---

## 3. Chống Gian Lận Kiểm Thử (Anti-Gaming Check)
- [ ] **Implementation File Verification**: file test và hàm test khai báo trong `Implementation File` thực sự tồn tại trên đĩa?
- [ ] **Target Validation**: hàm test có thực sự gọi đối tượng đích, không phải mock rỗng giả pass?
- [ ] **Meaningful Assertions**: có assertion định lượng trên context/metric (không chỉ `assert result is not None`)?
- [ ] **Real Environment Isolation**: có chạy với engine thật (`REQUIRE_ENGINE=1`) khi `IT-DESIGN` yêu cầu, và không bị retry che flaky?
- [ ] **Architecture Boundary**: `@process` có trả delta đúng `outputs=[...]`, không "ghi hộ" miền khác?
- [ ] **Silent Failure Coverage**: có test cho rollback im lặng / metric 0 / stale read (D06)?
- [ ] **Metric Semantics**: `avg_reward != 0` khi `avg_wall_hit_count > 0`; `debug_q_table_size` tăng khi học?

---

## 4. Bằng Chứng Thực Thi (Execution Evidence)

```bash
# Lệnh thực thi do Reviewer chạy trên Candidate SHA
$ .venv/bin/python -m pytest -q tests/test_engine_edit_contract.py
$ REQUIRE_ENGINE=1 .venv/bin/python run_experiments.py --config experiments_sanity.json --max-episodes 5 --headless
# [Dán raw output + exit code vào đây]
```

### Raw Metrics Evidence (`results/**/metrics.jsonl`)
```json
{"experiment_id": "sanity", "episode": 0, "avg_reward": 1.5, "avg_wall_hit_count": 12, "current_exploration_rate": 0.95, "debug_q_table_size": 64, "neural_loss": 0.4213}
```

---

## 5. Kết Luận & Quyết Định
- [ ] Đạt chuẩn 100% -> Chấp thuận cho phép commit & đóng Task.
- [ ] Chưa đạt chuẩn -> Yêu cầu sửa đổi với các lý do cụ thể bên dưới.

### Ghi chú lý do từ chối (nếu có):
> 
