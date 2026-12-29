# REVIEW-REQ-CORE-2026-001-r2: thẩm định độc lập (P02-REQ-REVIEW)

## 1. Review Control

| Trường | Giá trị |
|---|---|
| Artifact | `Documents/Requirements/REQ-CORE-2026-001-r2.md` (Draft) |
| SHA256 | `b201b3c64e24d95e6040c6efcb76203c8e57d5145a5998d024983a3b63b359e7` (khớp file, HANDOFF, PROJECT_STATE, run P01-003) |
| Run | `RUN-SDD-2026-001-P02-002` |
| Executor nguồn (P01) | `claude-code-9e1681f5`, session `9e1681f5-5d9c-458d-a192-6ceef2551e23` |
| Reviewer | `claude-subagent-p02r2-7d628f63`, session `7d628f63-4f66-4a24-9c40-cebef485eda1`, read-only |
| Standard instantiate | `…P02-002-STANDARD.yaml`, `ba40f436c0791800c1036b3842b919eaac0418ab7f3eaba683611a8970e0f0b9`, đóng băng trước R3 |
| Mã được đo | bản `git archive` của `269597a`; `../theus` `b3c7ebf`; mọi bản vá chỉ trong bộ nhớ |
| FEEDBACK / OCAP | `FBK-SDD-2026-001-001` active / clear |
| **Verdict** | **BLOCKED** (1 BLOCKER, 7 HIGH, 4 MEDIUM, 4 LOW) |

**Giới hạn độc lập (cần Human xác nhận tại G1).** Reviewer là subagent do chính executor P01 khởi
tạo (chủ repo đồng ý). Context riêng, không kế thừa hội thoại, nhưng biến
`CLAUDE_CODE_SESSION_ID` của harness vẫn là phiên của executor, `session_id` ở trên do reviewer tự
sinh, và cùng model.

**Input binding (R1).** REQ r2, FBK, INC-032, INC-033, REQ r1, AMEND, AGENTS.md, Profile, Domain
Pack, matrix, QGP, PROCESS_STANDARD P01 đều khớp SHA256 đã ghi; bảng đầy đủ trong run record.

## 2. Review Basis

`Process/P02-REQ-REVIEW/PROCESS_STANDARD.yaml`; QGP §6, §11, §17, §18; Profile `emotional-agent`;
Domain Pack `snn-rl-research`; `AGENTS.md` §5/§9; REQ r1, GATE G1 (hết hiệu lực), AMEND metric.

## 3. Kiểm chứng bằng chứng của REQ §1

| Claim | Đo lại | Kết luận |
|---|---|---|
| E1, E2 (reward, `neural_loss`) | chạy lại script của P01: 0.0 / không có; vá `edit()`: -30.4 / 8.6e-4 | Đúng về định tính; giá trị không cố định |
| E3, E5, E7 | không có / 0 / không có | Đúng |
| E4 | xung 15.763–16.649, trace 0.0 | Đúng |
| E6 | thời gian tăng 0; số xung khi ngủ trên mã gốc lần lượt 0, 0, 21, 0 (REQ: 15) | Phần "thời gian đứng yên" đúng; số xung ngẫu nhiên (L-01) |
| E8 | 1.038–1.042 | Đúng |
| E9, E10 | chạy lại `evidence/INC-033/multi.py`: 0 ancestor ×3; +10 cặp trùng mỗi vòng | Đúng |
| "checkpoint lưu trọng số cũ; resume mất synapse; gamma 0.95" | đọc mã `rl_processes.py:302`, `brain_biopsy_theus.py:323-374` | gamma đúng; phần còn lại mô tả **thiếu** (H-06) |

SHA256 ba file evidence `REQ-r2/` khớp run record.

## 4. Findings

Lệnh tái lập cho mọi số đo: chạy trên bản sao, `PYTHONPATH=/home/hoang/Repo/theus:.`,
`.venv/bin/python -B <script>`; script và output ở `Documents/QA/evidence/SDD-2026-001/P02-r2/`.

### BLOCKER

**B-01 (D12). Không AC nào buộc việc học thật sự làm thay đổi trạng thái trong pipeline đang chạy.**
REQ §3(b) yêu cầu "làm thay đổi trạng thái của nó", nhưng AC không kiểm điều đó.
- AC-02: bỏ hẳn `optimizer.step`, trọng số mạng Q không đổi một bit, vẫn có reward -48,1,
  `neural_loss` 3,2e-4, `avg_q_predicted` 0,039 (`probe_ac_green.out` mục E). Ngoài ra
  `metrics['neural_loss']` không được reset giữa episode, nên "≥1 episode có" đạt sau đúng một lần.
- AC-10: trọng số không được nhắc tới. `snn_learning_3factor_theus.py:113` cộng
  `syn.trace_fast` trên **object**, còn cập nhật trọng số (`:119`) đọc tensor `_fast_traces` chỉ bị
  decay, không bao giờ được cộng. Giả lập F3 đã sửa: object trace 1,0, tensor `[0,0]`, Δw chỉ còn
  weight decay (mục A). Đây là mắt xích đứt **thứ hai** của STDP, không có trong REQ hay INC-033.
  Vế "trace lớn nhất > 0" của AC-10 có bắt được hay không tuỳ test đọc object hay tensor.
- AC-11, AC-12: đạt hiển nhiên nếu trọng số SNN đứng yên (không mất synapse, không bão hoà).
- AC-09: mạng Q chưa học cũng cho Q khác nhau với vector khác nhau.
- Không AC nào đòi một lần chạy pipeline thật trên Candidate SHA báo cáo trạng thái từng cơ chế,
  là thứ chủ repo yêu cầu bàn giao.

Cần: AC cho từng cơ chế, đo trên pipeline thật, rằng trọng số (mạng Q và SNN) đổi **do tín hiệu
học** (có đối chứng: tắt tín hiệu thì không đổi ngoài decay); và một AC bàn giao báo cáo trạng thái
học tái lập được.

### HIGH

**H-01 (D11). Vector cảm xúc là hằng số; FR-08/AC-09 đạt khi tín hiệu không mang thông tin.**
`snn_rl_bridge.py:72` gộp mọi nơ-ron `fire_count > 0`; `fire_count` chỉ reset khi `full_reset`
(`rl_agent.py:237-238`), tức episode đầu. Truy vấn attention đòi `obs.shape == (16,)` (`:61`) trong
khi obs là dict/18 chiều, nên nhánh này không bao giờ dùng obs. Đo với vector đã nối trong bộ nhớ:
vector đổi lần cuối ở **step 6 trên 1.200**; episode 1–3 độ lệch chuẩn theo thời gian 0,00000
(`probe_gaps.out`). Cùng tập nơ-ron này dùng cho novelty (`:455-460`). Nối dây đúng FR-08 sẽ đưa
vào mạng Q một hằng số, và mọi AC vẫn đạt. Cần: yêu cầu và AC rằng biểu diễn SNN biến thiên theo
đầu vào/hoạt động gần đây (ngưỡng đo được).

**H-02. Ngữ nghĩa cập nhật Q sai mà không FR/AC nào chạm tới.**
(a) Không có xử lý trạng thái kết thúc: `rl_processes.py:298-303` luôn bootstrap
`gamma * max Q(s')` kể cả khi tới đích hoặc hết giờ; `observe_reward_and_learn` không nhận cờ done.
(b) Lệch thời điểm: hành động `a_t` được chọn với cảm xúc `E_t`, nhưng `Q(s_t,a_t)` được cập nhật
với `prev_emo = E_{t-1}` và target `s_{t+1}` với `E_t` (`:295`, `:300`). Đo: đầu vào khác ở 7 bước,
đúng những bước vector còn đổi; khi sửa H-01 thì sai ở hầu hết các bước. AC-18 chỉ kiểm gamma.
Cần: FR/AC "cập nhật dùng đúng đầu vào đã dùng để chọn hành động" và "trạng thái kết thúc không
bootstrap".

**H-03. Commitment không bảo vệ được gì trong STDP, và ngưỡng động là chết.**
`_commitment_impl` sửa ma trận `commit_states`; STDP giảm learning rate theo tensor
`syn_commit_states` (`:125`) chỉ dựng lại khi số synapse đổi. Đo: ma trận toàn SOLID, tensor STDP
vẫn `[0,0]` (mục B). `avg_reward` mà `snn_commitment_theus.py:57` đọc không bao giờ được ghi vào
SNN metrics (đo: `False`), nên ngưỡng luôn là `base*2`. AC-13 chỉ đếm số lần cập nhật. Cần: FR/AC
"synapse SOLID học chậm hơn trong đường học thật" (không chỉ dưới cách mạng).

**H-04 (D01). FR-15/AC-16 đạt trong khi tiến hoá quần thể vẫn sai.**
- Ancestor ghép theo `synapse_id` (`snn_advanced_features_theus.py:555, 601, 708`), trong khi mỗi
  agent có topology riêng. Đo: 963 ID chung, **0** ID cùng `(pre,post)` (mục D). REQ §7 có định danh
  đúng nhưng không FR nào áp cho ancestor.
- Coordinator chỉ ghi `population_performance` vào agent 0 (`multi_agent_coordinator.py:310-317`),
  nên chọn elite (`…advanced_features:583-587`) chỉ thấy agent 0 bất kể thành tích (đọc mã).
- `process_assimilate_ancestor` chạy **mỗi step** kèm nhiễu (`agent_step_pipeline.py:98`,
  `:715`). Đo: ancestor bằng đúng trọng số hiện tại, sau 300 step tương quan còn 0,875, mean|Δw|
  0,055 (mục C). Sửa F8 sẽ làm cơ chế này xoá dần tín hiệu học.

"Trọng số FLUID đổi về phía ancestor" đạt trong cả ba trường hợp. Cần AC: ghép theo `(pre,post)`,
elite đúng theo thành tích, tần suất/biên độ đồng hoá không lấn át học, và cách mạng được kích hoạt
từ pipeline chứ không chỉ gọi trực tiếp.

**H-05. Phạm vi không phủ "mỗi cơ chế học khai báo trong cấu hình" như §3 nói.**
- Học prototype (`clustering_rate`): `_clustering_impl` được import ở
  `snn_composite_theus.py:21` và **không bao giờ gọi**; đo: prototype đổi 3e-9 sau 4 episode.
- Không có FR: intrinsic reward (novelty + surprise, cộng vào reward học), imagination
  (`use_imagination=True`, không nơi nào gọi), pruning synapse REVOKED (không nơi nào gọi), điều
  biến chú ý RL→SNN. Danh sách FR-18 đóng và không gồm chúng.
- Cấu hình bị bỏ qua: `sleep_duration` khai báo 10, dùng 100 (`p_sleep_cycle.py:41`);
  `checkpoint_freq` khai báo 100, dùng 50 (`p_save_checkpoint.py:36`); `learning_rate` 0,1 không
  dùng. FR-17 nói "ít nhất `discount_factor`", AC-18 chỉ kiểm nó.
- Homeostasis, meta-homeostasis và commitment chạy **hai lần mỗi step**
  (`snn_composite_theus.py:88-92` và `agent_step_pipeline.py:93-108`); FR-18 "có test hành vi" không
  phát hiện.
- AC-19 ("một test hành vi đạt") không nêu hành vi nào là đúng, nên đo không được
  (P01-P1-02, P01-P3-02).

Cần: kiểm kê đầy đủ cơ chế và tham số khai báo; mỗi mục có tiêu chí hành vi hoặc được Human ghi rõ
ngoài phạm vi.

**H-06 (D02). Checkpoint/resume: FR-10/AC-11 chỉ kiểm synapse.**
Đo (`probe_resume.out`): `current_time` lưu 1234, nạp qua đúng đường resume
(`p_initialize_experiment.py:104`) được 0; ancestor mất. Đọc mã: không lưu optimizer Adam, RNG,
episode, config hash (`snn_persistence.py:40-98`). AC-11 đạt dù resume làm mất mạng Q. Trái
`I-EA-D02-3`, `I-EA-D06-2`; bảng §7 liệt kê "mạng Q, thời gian" nhưng không FR/AC nào kiểm. Cần:
FR/AC khôi phục mọi trạng thái học và diễn tập resume so với chạy liền mạch.

**H-07 (D06). Lỗi học bị nuốt mà AC vẫn xanh.**
FR-07/AC-07 chỉ nói lỗi đồng bộ context. `multi_agent_coordinator.py:200-204, 262-263` bắt mọi lỗi
của thinking/learning rồi in và chạy tiếp; `rl_agent.py:205-207` nuốt lỗi ngủ. Đo: cho 90% lần gọi
`update_q_learning` ném lỗi, 540 dòng "Error in Parallel Learning", pipeline kết thúc bình thường,
reward -2,22 và `neural_loss` 0,49, tức AC-02 đạt (mục F). Cần: lỗi trong bất kỳ đường học nào làm
run thất bại hoặc hiện thành metric có AC bằng 0.

### MEDIUM

**M-01 (D01/D14). Mất quyết định của Human về `experiment_id`.** G1 cũ chốt
`add_experiment_id_field`: record metrics MUST mang trường `experiment_id` (GATE G1 C-01). FBK §4 nói
nội dung còn đúng được mang sang, nhưng r2 không yêu cầu trường này (`I-EA-D02-1` cũng đòi). AC-03
không kiểm được định danh từ record.

**M-02. NFR-03 hiện không đạt được và tiêu chí yếu.** Không seed `torch`; hai lần chạy cùng config:
737 so với 900 lần STDP, reward -11,3 so với -60,7, synapse 1.038 so với 1.042 (`probe_nfr.out`).
"Cùng dấu reward" gần như luôn đạt; "cùng số synapse" đòi tính tất định chưa FR nào yêu cầu.

**M-03. AC-12, AC-16, AC-17 có thể đạt rỗng.** Silent GC xoá synapse ≤ 0,001 nên tỉ lệ "trọng số
bằng 0" bị che; synaptogenesis có thể thay gần hết synapse đã học mà số lượng vẫn đủ (cần đo tỉ lệ
synapse gốc còn sống). AC-17 đạt khi không chuyển gì (cần số synapse nhận > 0). Cấu hình sanity có 1
agent và cách mạng chỉ xét mỗi 100 episode, nên N=50 không bao giờ chạy cách mạng/đồng hoá.

**M-04. AC-08 chưa rõ tính khả thi.** Đo: `.venv` không có `pytest`, `ruff`, `pyright` (REQ chỉ nêu
pytest). Nợ lint/type chưa đo; `pytest -q` không giới hạn đường dẫn sẽ thu cả script cũ trong
`tests/`. "Exit 0 toàn repo" có thể buộc sửa ngoài phạm vi; cần nêu phạm vi kiểm.

### LOW

- **L-01.** E6 "15 xung" không tái lập (0/0/21/0). Output đa agent trong `REQ-r2/` không kèm script
  sinh ra trong danh sách evidence của run.
- **L-02.** AC-14 "thời gian tăng đúng 10" khoá thiết kế 1 tick mỗi bước ngủ; "tín hiệu ngủ đã định
  nghĩa" chưa đo được tới khi ADR trả lời Q3.
- **L-03.** §11 ghi "§6→FR-18", nhưng INC-033 §6 là mục Hạn chế, không liệt kê các cơ chế đó.
- **L-04.** NFR-02 so với mã gốc đang không học; chưa nêu config/số episode dùng để đo.

## 5. Bảng kiểm G1

| §4.2 | Kết quả |
|---|---|
| Vấn đề có thật, tái lập | Đạt (L-01) |
| Scope in/out | Không đạt: H-05 |
| FR đủ, đo được, không khoá giải pháp | Không đạt: H-01..H-07 (khoá giải pháp: chỉ L-02, nhẹ) |
| NFR kiểm chứng được | Đạt một phần: M-02, L-04 |
| D01/D02 | Đạt một phần |
| AC đo được, fail-before/pass-after, risk tier | Không đạt: B-01. Risk T2 hợp lý |

| QGP | Kết quả | Căn cứ |
|---|---|---|
| D01 | Đạt một phần | H-04, M-01 |
| D02 | Không đạt | H-06 |
| D04 | Đạt | §9 ràng buộc POP |
| D10 | Đạt | NFR-01 |
| D12 | Không đạt | B-01, H-07 |
| D14 | Đạt một phần | M-01, L-01, L-03 |

## 6. Parameter Review

### P01-REQ (run 003), gồm R4 bản instantiate

**R4.** `instantiate_sha256 9ac7e232…` tính lại khớp. Khoá đủ P1–P4, không hạ severity; FBK được đưa
vào input và diff. Hash `engine.py`, AGENTS, Profile, Pack, matrix, QGP, FBK, INC khớp.
`PROJECT_STATE` khớp HEAD; `HANDOFF` lúc run không tái kiểm được (đã đổi). Ghi nhận: R0, R1, R2 và
FBK cùng một giây (12:03:02), hoạt động R3 không có timestamp riêng; mtime của script và output đo
sau thời điểm instantiate nên không thấy backfill. **R4: chấp nhận, có ghi nhận.**

| Param | Kết quả |
|---|---|
| P01-P1-01 | Đạt |
| P01-P1-02 (HIGH) | **Không đạt**: AC-19 (và một phần AC-14) không có trạng thái/điều kiện kiểm cụ thể |
| P01-P1-03 (BLOCKER) | Đạt (mục D01/D02 có điền; thiếu sót nội dung ở H-06, M-01) |
| P01-P2-01, P2-02 | Đạt (git status không có thay đổi mã) |
| P01-P3-01 | Đạt |
| P01-P3-02 (HIGH) | **Không đạt**: cùng lỗi với P1-02 |
| P01-P3-03, P4-01 | Đạt |

**Bộ đếm.** Đề nghị ghi `SDD-2026-001/P01-REQ/P01-P1-02 = 1` và `.../P01-P3-02 = 1` (dưới ngưỡng
3; chỉ Human/OCAP được reset). Reviewer không sửa PROJECT_STATE.

### P02 (run này)

P1-01, P1-02, P1-03: đạt. P2-01, P3-01: đạt (không sửa REQ, không ký Gate). P3-02: đạt **có điều
kiện** (giới hạn độc lập ở §1). P4-01: đạt (không PASS). Lệch chuẩn: không cập nhật
`Documents/QA/README.md`, PROJECT_STATE, HANDOFF vì ngoài quyền ghi được giao.

## 7. Đã kiểm bằng cách nào

- **Đo/chạy:** toàn bộ số trong B-01, H-01, H-02(b), H-03, H-04 (ID, đồng hoá), H-05 (prototype,
  cấu hình), H-06 (`current_time`, ancestor), H-07, M-02, M-04; E1–E10.
- **Chỉ đọc mã:** H-02(a); chọn elite ở H-04; imagination/pruning không được gọi (grep); chạy hai lần
  homeostasis/commitment; optimizer/RNG không được lưu; nuốt lỗi ngủ.
- **Chưa làm:** chạy 50 episode; chạy đa agent qua pipeline; đo thời gian NFR-02; chạy
  ruff/pyright/pytest (chưa cài, không được cài).
- Các probe dùng episode ngắn (2–4) và dựng tình huống trong bộ nhớ; không chứng minh chất lượng học.

## 8. QA Verdict

**BLOCKED.** Ready for Gate G1: **No**. REQ r2 tốt hơn r1 nhiều, nhưng lặp lại nguyên nhân gốc mà FBK
nêu: có thể đạt mọi FR/AC trong khi mạng không học, hoặc học từ tín hiệu vô nghĩa.

## 9. Recommendation

1. `P02` → `review_failed`; `P01` mở run 004, soạn revision 3 (file mới).
2. Đóng B-01 và H-01..H-07: thêm FR/AC theo mục "Cần" của từng finding, mô tả hành vi, để ADR chọn
   giải pháp.
3. Đưa các mắt xích mới (trace tensor, cảm xúc bão hoà, commit tensor, ancestor theo ID và elite,
   clustering không chạy, resume, nuốt lỗi) vào INC-033 hoặc FBK qua bản bổ sung có kiểm soát.
4. M-01..M-04 xử lý trong revision 3; Human xác nhận giới hạn độc lập, bộ đếm vi phạm và Q1, Q2, Q6.
