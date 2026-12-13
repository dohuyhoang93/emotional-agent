# Domain Pack — SNN-RL Research (Emotional-Agent)

> **Phiên bản:** `0.1.0`
> **Trạng thái:** `Approved` — baseline port SDD v3.1.1 (`SDD-PORT-2026-001`, 2026-12-13)
> **Áp dụng cho:** nghiên cứu agent lai Spiking Neural Network + Q-Learning, mô phỏng
> tiến hoá quần thể (Neural Darwinism), sleep consolidation, social learning.
> **Nguyên tắc:** pack này **bổ sung** invariant/câu hỏi cho Core (D01–D16); không làm yếu Core.

---

## 1. Mô hình định danh miền (D01)

Các thực thể cần **định danh bất biến** riêng:

| Thực thể | Định danh | Không dùng làm định danh |
|---|---|---|
| Experiment | `experiment_id` / tên config + `started_at` | `status`, đường dẫn kết quả, index mảng |
| Episode | `(experiment_id, episode_index)` | `total_episodes` hiện thời, counter có thể reset |
| Agent | `agent_id` (ổn định qua episode) | vị trí, generation, `current_exploration_rate` |
| Run record | `RUN-<CYCLE>-Pxx-<NNN>` | timestamp file, hash tạm |
| Checkpoint | `checkpoint_ep_<N>` + `experiment_id` | thư mục mới nhất (heuristic) |
| Gate/APR | `GATE-<CYCLE>-<Gx>`, `APR-<PROJECT>-<YYYY>-<NNN>` | commit message, đường dẫn |

**Invariant SNN-RL:**
- `I-EA-D01-1`: Episode index là bất biến trong một run; counter context (`sig_episode_counter`)
  không được dùng làm khoá lịch sử khi có resume.
- `I-EA-D01-2`: Không suy ra "run gần nhất" bằng `mtime` khi aggregate; dùng `experiment_id`
  + run record.
- `I-EA-D01-3`: `agent_id` không bị tái sử dụng sau revolution/loại bỏ agent.

---

## 2. Vòng đời dữ liệu thực nghiệm (D02)

- `I-EA-D02-1`: `results/**/metrics.jsonl` append-only theo run; mỗi dòng có `episode`,
  `experiment_id`, timestamp, và tập metric đủ nghĩa.
- `I-EA-D02-2`: Không ghi trùng episode trong cùng run; aggregate phải dedupe theo
  `(experiment_id, episode)` nếu file bị nối từ run trước.
- `I-EA-D02-3`: Checkpoint có manifest (config hash, episode, RNG state); resume phải
  tái lập được đường học, không im lặng khởi tạo lại.
- `I-EA-D02-4`: Không hard-delete kết quả đã công bố; muốn loại bỏ phải đánh dấu
  `superseded` + lý do.
- `I-EA-D02-5`: `logs/audit.log` không chứa secret/API key/token.

---

## 3. Trạng thái & đồng thời (D03)

- `I-EA-D03-1`: Mọi commit context đi qua CAS/version của Theus Core; version phải được
  đọc **trước** khi mutate (`engine.edit()` — INC-032).
- `I-EA-D03-2`: Không có lost update giữa process song song; process outputs khai báo
  tường minh miền ghi.
- `I-EA-D03-3`: `reset()` episode là thao tác có hợp đồng rõ (reset cái gì, giữ cái gì),
  không phụ thuộc thứ tự ngầm.

---

## 4. Quyền ghi & ranh giới POP (D04 — interpreted)

Repo không có authz/tenancy đa người dùng. D04 được áp dụng theo nghĩa **quyền ghi**:

- `I-EA-D04-1`: Chỉ `@process` với `outputs=[...]` hoặc `with engine.edit()` được mutate
  context; ngoài ra là read-only.
- `I-EA-D04-2`: `outputs` phải khai báo đúng miền ghi; không process nào ghi "hộ" miền của
  process khác.
- `I-EA-D04-3`: Khởi tạo ban đầu (network, heavy tensor) phải nằm trong khối
  `with engine.edit()` an toàn, không rải rác.
- `I-EA-D04-4`: Agent/tool ngoài (dashboard, script phân tích) chỉ đọc artifact, không ghi
  ngược vào context đang chạy.

---

## 5. Hợp đồng (D05)

- `I-EA-D05-1`: Hàm công khai của `TheusEngine` (`state`, `edit`, `compare_and_swap`,
  `reset`) có hợp đồng version/rollback được test.
- `I-EA-D05-2`: `outputs` của `@process` là hợp đồng: đổi tên/miền ghi là thay đổi phá vỡ.
- `I-EA-D05-3`: Schema context (`specs/context_schema.yaml`) phải khớp
  `src/core/context.py`; lệch schema là blocker.

---

## 6. Thất bại, phục hồi & im lặng (D06)

- `I-EA-D06-1`: Silent failure là lớp lỗi hạng nhất: rollback im lặng, metric 0, stale read,
  nuốt exception đều phải có test phát hiện.
- `I-EA-D06-2`: Checkpoint/resume có diễn tập thực tế (resume từ `checkpoint_ep_N` và so
  metric với run liền mạch).
- `I-EA-D06-3`: Lỗi downstream (env/agent) không được làm hỏng artifact đã ghi.

---

## 7. Observability (D07)

- `I-EA-D07-1`: `src/logger.py` là đường log chuẩn (`silent/info/debug/verbose`);
  `--headless` ghi `logs/audit.log`.
- `I-EA-D07-2`: Mỗi episode có dòng metric đủ trường: reward (extrinsic/intrinsic/total),
  wall hits, exploration rate, Q-table size, neural loss (khi có).
- `I-EA-D07-3`: Dashboard đọc từ `results/**/metrics.jsonl` mới nhất qua
  `resolve_metrics_path()`; sai đường dẫn là lỗi observability, không phải "no data".

---

## 8. Hiệu năng (D08)

- `I-EA-D08-1`: Commit context phải ~O(1) theo số trường: process trả delta, không trả
  full dict (INC-030).
- `I-EA-D08-2`: Tensor lớn không bị deepcopy (tiền tố `heavy_`); đo memory khi thêm trường.
- `I-EA-D08-3`: Sanity run `--max-episodes N` có ngân sách thời gian rõ; regression
  latency phải được ghi bằng số đo.

---

## 9. Threat model tối thiểu (D09)

- Secret/API key trong config/log/checkpoint.
- Artifact không tin cậy (checkpoint/config) được load không kiểm tra.
- Dependency có CVE/license không tương thích Apache-2.0.
- Rò rỉ dữ liệu thực nghiệm ra ngoài khi chia sẻ `results/`.

---

## 10. Test bắt buộc cho SNN-RL (D12)

- 4 lớp chức năng + **silent-rollback**, **metric-zero-vs-wall-hit**, **q-table-growth**,
  **checkpoint-resume**, **determinism-seed**.
- Test D01: hai run khác `experiment_id` không va chạm episode/metric.
- Test D02: metrics append-only; không trùng episode; resume không tạo lại episode 0.
- Test D05: `engine.edit()` commit đúng giá trị đã ghi; `state` property không rollback.
- Test D12: fix finding có regression test fail-before / pass-after.

---

## 11. Gate mapping gợi ý (SDD v3.1.1: G1–G9 + Observe/Evaluate)

| Gate | Process | Trọng tâm SNN-RL |
|---|---|---|
| G1 | `P03-G1` | Câu hỏi nghiên cứu, metric thành công, phạm vi thí nghiệm, AC đo được |
| G2 | `P06-G2` | Kiến trúc agent/context/engine; chưa chấp nhận rủi ro, chưa cấp quyền code |
| G3 | `P09-G3` | SFMECA silent failure, metric validity, checkpoint, performance |
| G4 | `P12-G4` | SPEC hành vi học, metric semantics, forbidden behaviors |
| G5 | `P15-G5` | Test design 4 lớp + đối kháng silent-rollback/metric-zero/determinism |
| G6 | `P18-G6` | Code Design: process outputs, context schema, engine contract, patch cross-repo, test seam |
| G7 | `P21-G7` | TASK + APR scope file (kể cả `../theus/`), verification plan |
| G8 | `P24-G8` | Candidate SHA review độc lập, chống scope creep & anti-gaming |
| G9 | `P26-G9` | Final QA trên Candidate SHA: pytest + sanity + metric semantics + performance |
| OE | `Observe & Evaluate` | Theo dõi chất lượng học, drift metric, incident (`INC-*`) |
