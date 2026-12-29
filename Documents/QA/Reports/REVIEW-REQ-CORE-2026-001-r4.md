# REVIEW-REQ-CORE-2026-001-r4: delta review độc lập (P02-REQ-REVIEW, run 004)

## 1. Review Control

| Trường | Giá trị |
|---|---|
| Artifact | `Documents/Requirements/REQ-CORE-2026-001-r4.md` |
| SHA256 | `a702a08786469577c106d7a0010db25c74a087a788ccb719760535ee0e3a4d39` (khớp run P01-005) |
| Run | `RUN-SDD-2026-001-P02-004` |
| Executor nguồn | `claude-code-9e1681f5` |
| Reviewer | `claude-subagent-p02r2-7d628f63`, session `87b51f9a-8dbf-4d62-8e81-999d827df350`, read-only |
| Standard instantiate | `29dbe1e1120c38e3df3456abafb10d206606a2b432d57c5597e36919a8379a0b`, đóng băng trước khi đọc diff |
| Phạm vi | diff r3 → r4: đóng R3-M1..M7, L1..L4; BLOCKER/HIGH/MEDIUM mới |
| **Verdict** | **PASS_WITH_CONDITIONS**: nội dung REQ đạt; còn 1 điều kiện quy trình (C1) chờ Human |

**Giới hạn độc lập (Human xác nhận tại G1).** Cùng reviewer instance đã làm run 002 và 003, cùng
model, dùng chung session harness với executor; r4 được viết theo khuyến nghị của reviewer này.

**Input binding.** Các input của P01-005 khớp SHA256, trừ PROJECT_STATE và HANDOFF đã cập nhật khi
P01 đóng run.

## 2. Đóng điều kiện

| ID | Kết luận | Căn cứ |
|---|---|---|
| R3-M1 | Đóng | FR-30: novelty từ hoạt động gần đây, khác nhau giữa quen/mới, không là hằng số |
| R3-M2 | Đóng | FR-07 định nghĩa đầu vào cho `s_t` và target `s_{t+1}`; cách tính là Q9 (ADR) |
| R3-M3 | Đóng | FR-29 theo luật đang có (nơ-ron nhận tiến về nơ-ron bắn), rate từ config |
| R3-M4 | Đóng ở mức REQ | FR-20: tín hiệu khác 0 thì có synapse đổi quá decay, bằng 0 thì không (xem N-1) |
| R3-M5 | Đóng | FR-06 gồm lưu/nạp checkpoint, không chạy tiếp từ episode 0 (xem N-2) |
| R3-M6 | Đóng | FR-36 (hysteria), FR-37 (suy giảm khám phá); tổng 37 FR |
| R3-M7 | Đóng | FR-08 dùng ngưỡng ảnh hưởng, không buộc cửa sổ cắt cứng |
| R3-L1..L4 | Đóng | quy tắc phạm vi tách khỏi FR; danh sách FR cần bằng chứng pipeline; chu kỳ qua config; lệnh sinh evidence |
| R3-L5 | Để Human | cố ý không sửa; agent không sửa counter |

## 3. Findings mới

Không có BLOCKER, HIGH hay MEDIUM về nội dung REQ.

### LOW (không chặn, xử lý ở SPEC/Test Design)

- **N-1.** FR-20 không nằm trong danh sách bắt buộc bằng chứng pipeline, nên test dựng có thể bơm
  tín hiệu ngủ mà pipeline không bao giờ sinh. §3 (đo trên pipeline thật) vẫn áp dụng; Test Design
  nên lấy tín hiệu do pipeline sinh. Câu "FR còn lại được dùng test dựng tình huống" cũng nên đọc
  cùng §3.
- **N-2.** FR-26 vẫn cho chạy tiếp khi checkpoint thiếu trường, chỉ cảnh báo. Không im lặng nên
  không trái `I-EA-D02-3`, nhưng SPEC nên quy định có cần người dùng yêu cầu rõ hay không.
- **N-3.** FR-29 "khoảng cách giảm": khi một nơ-ron nhận có nhiều nguồn bắn, khoảng cách tới từng
  nguồn không nhất thiết giảm; test cần dựng một nguồn.

## 4. Quy trình: P01 run 005

`instantiate_sha256 a7c17113…` tính lại khớp; khoá đủ P1–P4, không hạ severity. **Thứ tự hoạt động
thì reviewer không xác nhận được:**

- Run record ghi "đọc lại mã cho FR-29, FR-06 (**trước run**)".
- STANDARD tạo lúc 13:21:58.80, REQ r4 tạo lúc 13:22:00.83 (2 giây sau). Suy ra nội dung sửa đã
  được soạn trước khi instantiate.
- Activity "đo hiện trạng sau instantiate" có `evidence: []`.

`AGENTS.md` §2.5 và stop condition §7.19 quy định hoạt động nghiệp vụ trước instantiate làm run
INVALID. Đọc input trước instantiate là hợp lệ (§6.2); soạn sẵn nội dung revision thì khó coi là
đọc input. Reviewer không có quyền miễn trừ. Ở run 003 reviewer đã chấp nhận run P01-004 mà không
xét kỹ điểm này (addendum INC-033 cũng được viết trước run); Human nên xét cả hai.

| Điều kiện | Nội dung | Owner | Hạn | Cách xác minh |
|---|---|---|---|---|
| C1 | Phán quyết P01-005 hợp lệ hay INVALID, và có tính vào counter không | Human | trước khi ký G1 | ghi trong GATE G1 hoặc OCAP; nếu INVALID thì chạy lại P01 và delta review |

## 5. Đã kiểm và chưa kiểm

Đã kiểm: diff r3 → r4, hash input và STANDARD P01-005, thời điểm tạo file, tham số `--episodes`
của script đo, mã hysteria và suy giảm khám phá. Không chạy lại phép đo nào; không AC nào được chạy
vì chưa có test.

## 6. Verdict

**PASS_WITH_CONDITIONS.** R3-M1..M7 và L1..L4 đã đóng. Gate G1 sẵn sàng sau khi Human quyết C1,
chốt Q1, Q2, Q6, Q7 và xác nhận giới hạn độc lập.
