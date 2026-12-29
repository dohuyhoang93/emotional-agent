# REVIEW-REQ-CORE-2026-001-r3: thẩm định độc lập (P02-REQ-REVIEW, run 003)

## 1. Review Control

| Trường | Giá trị |
|---|---|
| Artifact | `Documents/Requirements/REQ-CORE-2026-001-r3.md` (Draft) |
| SHA256 | `0cc9df58482c5f38fd3db50d82aee8ba8d4e53aabd12b2de61934407658656cf` (khớp run P01-004) |
| Run | `RUN-SDD-2026-001-P02-003` |
| Executor nguồn | `claude-code-9e1681f5` |
| Reviewer | `claude-subagent-p02r2-7d628f63`, session `c3b0a0e1-7d62-4f63-9a31-002003000003`, read-only |
| Standard instantiate | `b472d26018166e2ed2c42e720b05b59932a64b34a4dbe0cca481e75e4b251e0d`, đóng băng trước R3 |
| Mã được đo | bản `git archive` của `269597a`, `../theus` `b3c7ebf`; bản vá chỉ trên bản sao |
| FEEDBACK / OCAP | `FBK-SDD-2026-001-001` active / clear (2 counter = 1) |
| **Verdict** | **PASS_WITH_CONDITIONS** (0 BLOCKER, 0 HIGH, 7 MEDIUM, 5 LOW) |

**Giới hạn độc lập (Human xác nhận tại G1).** Cùng reviewer instance đã làm run 002, được executor
gọi tiếp; `session_id` harness dùng chung với executor, id trên do reviewer tự đặt; cùng model. R3
được viết theo khuyến nghị của chính reviewer, nên góc nhìn không còn mới.

**Input binding.** Mọi input của P01-004, REQ r3 và evidence `REQ-r3/` khớp SHA256. PROJECT_STATE,
HANDOFF đã đổi sau khi P01 đóng; giá trị P01 ghi (`7ca90da3…`, `117267d6…`) trùng giá trị reviewer
đo ở run 002.

**Review Basis:** như run 002, cộng báo cáo run 002 và INC-033-ADD-01.

## 2. Trạng thái finding của run 002

| Finding | Kết luận | Căn cứ / phần còn lại |
|---|---|---|
| B-01 | **Đóng** | FR-02, 12, 14 đòi trọng số đổi có đối chứng; FR-28 báo cáo bàn giao |
| H-01 | **Đóng phần lớn** | FR-07/08; hành vi hiện tại của vector cảm xúc trượt FR-08 (đổi 2%/0%). Novelty chưa phủ: R3-M1 |
| H-02 | **Đóng phần lớn** | FR-09, 10. Đầu vào của target `s_{t+1}` chưa phủ: R3-M2 |
| H-03 | Đóng | FR-18, 19 (L-02) |
| H-04 | Đóng | FR-22, 23 |
| H-05 | **Đóng phần lớn** | FR-27, 29–36; còn R3-M3, R3-M6 |
| H-06 | Đóng | FR-26 đòi khớp hành vi nên bắt được trạng thái bị thiếu (R3-M5 về lỗi nạp) |
| H-07 | Đóng phần lớn | FR-06; thiếu đường checkpoint: R3-M5 |
| M-01, M-02, M-03, M-04 | Đóng | FR-05; FR-25; FR-16/24; NFR-06 (phần ngủ: R3-M4) |
| L-01..L-04 | Đóng | §1, FR-20, §11, NFR-02 |

## 3. Findings mới hoặc còn lại

Probe và output: `Documents/QA/evidence/SDD-2026-001/P02-r3/`. Không có BLOCKER/HIGH.

### MEDIUM (đóng trước khi ký G1)

**R3-M1 (D11). FR-30 đạt khi intrinsic reward là hằng số.** `compute_intrinsic_reward_snn` dùng
`fire_count > 0` (`snn_rl_bridge.py:455-460`), cùng gốc với H-01. Đo: từ episode 2, novelty
= 0,372746 ở mọi step (std 5,6e-17). FR-30 chỉ đòi "bằng công thức đã khai báo". Safety veto
(FR-32) cũng dựa trên giá trị này. Trọng số intrinsic mặc định 0,1 nên ảnh hưởng nhỏ hơn H-01.
*Điều kiện:* novelty phụ thuộc hoạt động gần đây và thay đổi theo đầu vào.

**R3-M2 (D11). Đầu vào của target chưa được định nghĩa.** FR-09 chỉ nói `Q(s_t,a_t)`. Mã tính
`max Q(s_{t+1}, E_t)` (`rl_processes.py:300`), vì `E_{t+1}` chưa có lúc học. FR-07 ("đầu vào ở mỗi
step bằng đúng vector SNN của step đó") đọc theo nghĩa đen còn chấp nhận hoặc đòi giá trị cũ này.
*Điều kiện:* nêu target dùng trạng thái SNN ứng với `s_{t+1}`, hoặc ghi thành câu hỏi mở cho ADR.

**R3-M3 (D05). FR-29 mô tả sai cơ chế đang có.** AC: "prototype nơ-ron **bắn** tiến gần **đầu
vào**". `_clustering_impl_vectorized` (`snn_learning_theus.py:30-107`) kéo prototype của nơ-ron
**nhận** (post) về prototype của nơ-ron bắn (pre), learning rate viết cứng 0,001, bỏ qua
`clustering_rate`. Đạt AC theo câu chữ đòi thay luật học, điều REQ không nêu lý do. *Điều kiện:*
sửa AC theo luật hiện có, hoặc nói rõ là đổi luật và để ADR quyết.

**R3-M4. FR-20 đạt khi ngủ không học gì.** "Trọng số chỉ đổi theo tín hiệu ngủ" đúng rỗng nếu trọng
số không đổi. §3(b) đòi đổi do tín hiệu học. *Điều kiện:* run thật có synapse đổi quá decay trong
lúc ngủ; tín hiệu ngủ = 0 thì không.

**R3-M5 (D02/D06). Nạp checkpoint hỏng vẫn chạy tiếp từ đầu.**
`p_initialize_experiment.py:140-143` bắt lỗi, đặt `start_episode = 0` và chạy tiếp (đọc mã); lỗi
nạp mạng Q chỉ cảnh báo (`:122`). FR-06 không liệt kê đường lưu/nạp; FR-26 chỉ đòi cảnh báo khi
thiếu trường. Trái `I-EA-D02-3` ("không im lặng khởi tạo lại"). *Điều kiện:* lưu/nạp lỗi thì run
thất bại; checkpoint cũ thiếu trường chỉ được nạp khi được yêu cầu rõ.

**R3-M6. Kiểm kê còn thiếu hai cơ chế đang chạy.** Hysteria dampener
(`snn_composite_theus.py:62`, nhân ngưỡng khi bão hoà) và exploration decay (bất biến `EA-DECAY`)
không có FR nào. FR-36 cho phép bổ sung, nên đây là lúc bổ sung. *Điều kiện:* thêm FR hoặc Human
ghi ngoài phạm vi.

**R3-M7 (khoá giải pháp). FR-08 "hoạt động cũ hơn một cửa sổ khai báo không đóng góp"** buộc cửa
sổ cắt cứng và loại trace suy giảm mũ (dạng mã đang dùng cho `firing_traces`, decay 0,999).
*Điều kiện:* "ảnh hưởng của hoạt động cũ hơn cửa sổ nằm dưới ngưỡng khai báo".

### LOW (không chặn)

- **R3-L1.** FR-36 là quy tắc quản trị, không đo được, trong khi FR-28 đòi "mọi FR đạt". Nên chuyển
  sang §9.
- **R3-L2.** §3 đòi đo trên pipeline thật, nhiều AC là test dựng tình huống (13, 18, 21–24, 31, 32,
  35). SOLID cần 20 episode đúng liên tiếp nên có thể không xuất hiện khi chạy thật. Nên nói rõ AC
  dạng test là chấp nhận được và FR nào bắt buộc có bằng chứng pipeline.
- **R3-L3.** Chu kỳ social/sleep/cách mạng viết cứng 25/100 trong `orchestrator_flux.yaml`; "Đa
  agent test" với chu kỳ rút ngắn cần cấu hình được chúng, FR-27 chưa nêu.
- **R3-L4.** `stdp_wired.jsonl` không ghi lệnh sinh (phải tự suy: áp patch INC-033, chạy
  `fix_stdp_trace.py`, rồi `measure_learning_state.py --patch-edit`).
- **R3-L5.** Counter trong PROJECT_STATE ghi `last_violation` 13:17:32 (giờ đóng run 004) cho vi
  phạm của run 003.

### Để lại cho SPEC / Test Design (không chặn G1)

Dung sai cho "vector đổi" (FR-08: vector trạng thái hiện đã "đổi" 100% step với khoảng cách ~6e-3);
dung sai FR-18 khi có weight decay và clip; tương quan FR-23 không thấy co giãn đều; RNG dùng chung
trong `ThreadPoolExecutor` cho FR-25 đa agent; dựng tình huống cho FR-22/31/32/35; kết thúc
episode đa agent cho FR-10; đo NFR-02 theo step thay vì episode (độ dài episode dao động); test
`synapse_id` không tái sử dụng.

## 4. Kiểm chứng bằng chứng của REQ r3

Số ổn định STDP được tái lập về định tính: hai lần chạy còn **29** và **102** synapse (REQ: 4 và
181), eligibility 136,8 và 144,1 (REQ: 94,5 và 36,1) trên khoảng 1.040 ban đầu
(`stdp_wired_repro.jsonl`). Kết luận "ổn định là bắt buộc" đúng; giá trị cụ thể dao động mạnh. Các
evidence `REQ-r2/`, `P02-r2/` đã kiểm ở run 002 trên cùng commit.

FR-16 và FR-15 khả thi hay không phụ thuộc cơ chế ổn định ADR chọn (Q5); chưa ai chứng minh được.

## 5. Bảng kiểm G1

| §4.2 | Kết quả |
|---|---|
| Vấn đề có thật, tái lập | Đạt (R3-L4) |
| Scope in/out | Đạt, trừ R3-M6 |
| FR đo được, không khoá giải pháp | Đạt có điều kiện: R3-M1..M4, M7 |
| NFR | Đạt |
| D01/D02 | Đạt; R3-M5 |
| AC, fail-before/pass-after, risk tier, ràng buộc | Đạt (NFR-07; T2 hợp lý) |

| QGP | Kết quả |
|---|---|
| D01, D04, D10 | Đạt |
| D02 | Đạt có điều kiện (R3-M5) |
| D12 | Đạt có điều kiện (R3-M1, M4) |
| D14 | Đạt (R3-L4, L5) |

## 6. Parameter Review

**P01 run 004, R4:** `instantiate_sha256 9376fc65…` tính lại khớp; khoá đủ P1–P4, không hạ
severity; input và diff phản ánh FBK, report run 002, INC-033-ADD-01. **Chấp nhận.** Ghi nhận:
hoạt động R3 vẫn không có timestamp riêng.

| Param | Kết quả |
|---|---|
| P01-P1-01, P1-03, P2-01, P2-02, P3-01, P3-03, P4-01 | Đạt |
| P01-P1-02, P01-P3-02 | Đạt (FR-36 là ngoại lệ không phải hành vi, R3-L1) |

Không tăng counter. Hai counter = 1 từ run 003 đã được ghi.

**P02:** P1-01..03, P2-01, P3-01, P4-01 đạt; P3-02 đạt có điều kiện (§1). Không cập nhật
`Documents/QA/README.md`, PROJECT_STATE, HANDOFF vì ngoài quyền ghi.

## 7. Cách kiểm

- **Đo trên bản sao (run này):** novelty và vector (R3-M1, H-01), ổn định STDP.
- **Đọc mã (run này):** R3-M2, M3, M5, M6, L3; quarantine và safety trigger.
- **Dựa vào run 002:** các số đo của hành vi mã gốc (cùng commit, mã không đổi).
- **Chưa làm:** không AC nào được chạy vì chưa có test; không chạy 50 episode, đa agent qua
  pipeline, lint/type.

## 8. QA Verdict

**PASS_WITH_CONDITIONS.** Ready for Gate G1: **chỉ sau khi R3-M1..M7 được đóng.**

| Điều kiện | Nội dung | Owner | Hạn | Cách xác minh |
|---|---|---|---|---|
| R3-M1..M5, M7 | câu "Điều kiện" ở §3 | P01 (soạn), Human (duyệt) | trước khi ký G1 | revision mới + delta review, hoặc quyết định ghi trong GATE G1 |
| R3-M6 | thêm FR hoặc ghi ngoài phạm vi | Human | trước khi ký G1 | như trên |

Nếu sửa REQ (revision 4), SHA đổi và verdict này không tự chuyển sang; chỉ cần delta review phần
đổi. Nếu Human chốt các điều kiện trong GATE G1 (cách G1 trước đã làm), REQ giữ nguyên và P10 phải
mang chúng vào SPEC.

## 9. Recommendation

1. P02 `completed`; P03-G1 chờ đóng điều kiện.
2. Human quyết Q1, Q2, Q6, Q7, R3-M6 và xác nhận giới hạn độc lập. Nên cân nhắc một reviewer mới
   hoặc tự rà FR-07..16 trước khi ký, vì phạm vi lớn và reviewer này đã tham gia định hình r3.
