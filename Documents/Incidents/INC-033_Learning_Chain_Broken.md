---
id: INC-033
namespace: emotional-agent
title: Chuỗi học SNN/cảm xúc đứt ở nhiều mắt xích ngoài INC-032
area: snn / rl-bridge / plasticity / multi-agent
severity: critical
status: open
detected_at: '2026-12-29'
reporter: Claude Code (claude-sonnet-5-6), theo yêu cầu của Human Architect
baseline: {emotional_agent: 269597a, theus: b3c7ebf}
related: [INC-032, REQ-CORE-2026-001, ADR-007]
fixed_in: null
---

# INC-033: Chuỗi học đứt ở nhiều mắt xích ngoài INC-032

## 1. Tóm tắt

Vá INC-032 (và các mục của REQ-CORE-2026-001) **không đủ** để khôi phục hệ thống học. Mạng gated
(Deep RL) học lại được, nhưng SNN không học, cảm xúc không tới được mạng Q, và một số cơ chế
(ngủ mơ, commitment, cách mạng, ức chế bên) không hoạt động. Khi nối lại STDP, mạng synapse
**sụp đổ**, nên đây không chỉ là lỗi đấu nối.

## 2. Các mắt xích đứt

"Đo" = quan sát khi chạy trên bản sao; "Đọc mã" = chưa chạy kiểm chứng.

| ID | Lỗi | Vị trí | Bằng chứng | Patch thử |
|----|-----|--------|------------|-----------|
| F1 | `edit()` rollback mọi write (INC-032) | `theus/engine.py` | Đo: `avg_reward = 0.0` | Có |
| F2 | Vector cảm xúc và trạng thái SNN bị tính rồi bỏ | `snn_composite_theus.py` | Đo: 600/600 vector khác 0, RL nhận `None` | Có |
| F3 | STDP đọc `spike_queue`, xung lại ghi vào `spike_buffer` | `snn_learning_3factor_theus.py` | Đo: 16.451 xung, trace lớn nhất = 0 | Có |
| F4 | Trọng số học trong tensor không ghi về synapse object: Darwinism dựng lại ma trận từ trọng số cũ, checkpoint lưu trọng số cũ | `snn_context_theus.py` | Đọc mã; sau patch đo được 0 sai lệch | Có |
| F5 | `current_episode` phía RL luôn 0 nên commitment chỉ cập nhật một lần | `p_advance_episode.py` | Đo: max correct = 1 sau 3 episode | Có |
| F6 | Ngủ mơ: thời gian đứng yên, không xung | `rl_agent.py::dream_step` | Đo: 10 bước, time 900→900, 0 xung | Có |
| F7 | Ức chế bên (WTA) không bao giờ chạy (cùng nguyên nhân F3) | `snn_advanced_features_theus.py` | Đo: metric `wta_*` trống | Không |
| F8 | Cách mạng không bao giờ xảy ra: giá trị khởi tạo ancestor bị bỏ | `_revolution_impl`, `p_perform_revolution.py` | Đo (gọi trực tiếp): 3 lần gọi, 0 ancestor | Không |
| F9 | Học xã hội nhân đôi synapse, không qua quarantine | `snn_social_learning_theus.py` | Đo (gọi trực tiếp): +10 cặp trùng mỗi vòng | Không |
| F10 | Resume khớp synapse theo ID trên topology mới, synapse mọc thêm bị mất | `brain_biopsy_theus.py` | Đọc mã | Không |
| F11 | `gamma = 0.95` viết cứng, bỏ qua `discount_factor` | `rl_processes.py` | Đọc mã | Không |

Ngoài ra REQ-CORE-2026-001 đã ghi: aggregate sai output contract, `metrics.jsonl` trùng episode.

## 3. Rủi ro ổn định khi nối lại STDP

| Biến thể (3 episode, 1 agent) | Synapse còn lại | `avg_reward` episode cuối |
|---|---|---|
| Trước patch (STDP không chạy) | khoảng 1.000 (GC 0) | không so sánh |
| Patch F1–F6 | 9 và 23 (hai lần chạy) | -47,3 |
| Patch F1–F6 + chặn trace trong [0; 0,5] | 1.041 | -27,7 |

Nguyên nhân nhiều khả năng (suy luận, chưa tách biến): eligibility không có trần (đo được tới 71),
dopamine = `tanh(td_error)`, nên trọng số bị kéo về 0 và bị Silent GC xoá. Giá trị 0,5 là tuỳ chọn
để thử, **không phải đề xuất tham số**. Hai cột reward không đủ mẫu để kết luận chất lượng học.

## 4. Quyết định cần Human

1. **Phạm vi:** F2–F10 nằm ngoài REQ-CORE-2026-001. REQ §4.2 loại trừ thay đổi hyperparameter và
   kiến trúc SNN/RL, mà mục 3 ở trên cần đúng loại thay đổi đó. Muốn đưa vào chu kỳ SDD-2026-001
   thì cần FEEDBACK và revision REQ, ADR; nếu không thì mở chu kỳ mới.
2. **Cơ chế ổn định STDP:** trần eligibility, chuẩn hoá trọng số, giảm learning rate, hay đổi tín
   hiệu dopamine.
3. **Ngữ nghĩa ngủ mơ:** patch thử dùng dream reward làm dopamine.
4. **WTA và học xã hội:** ức chế trên tập nơ-ron nào; synapse nhận từ elite có phải qua quarantine.

## 5. Tái lập

Chạy trên **bản sao** (không chạy trong repo vì pipeline ghi `results/`, `logs/`):

```bash
mkdir /tmp/inc033 && git archive 269597a | tar -x -C /tmp/inc033 && cd /tmp/inc033
export PYTHONPATH=/home/hoang/Repo/theus:. PYTHONDONTWRITEBYTECODE=1
PY=/home/hoang/Repo/emotional-agent/.venv/bin/python
EV=/home/hoang/Repo/emotional-agent/Documents/QA/evidence/INC-033
$PY $EV/probe.py stock      # F1, F2
$PY $EV/probe.py patched    # vá edit() trong bộ nhớ
$PY $EV/multi.py            # F8, F9
git init -q && git apply $EV/candidate-emotional-agent.patch
$PY $EV/audit.py            # đo sau patch (tự vá edit() trong bộ nhớ)
$PY $EV/stab.py plain && rm -rf results && $PY $EV/stab.py clip
```

Số "trước patch" của F3, F5, F6, F7 lấy từ một lần chạy `audit.py` trên mã gốc, có vá tạm F1 và F2
trong bộ nhớ; bản `audit.py` lưu kèm đã bỏ đoạn vá F2 (dòng `pass`), nên muốn đo lại số trước patch
phải thêm lại đoạn đó. `candidate-theus.patch` mới được kiểm `git apply --check`; các số đo F1 dùng
bản vá tương đương trong bộ nhớ. Seed không cố định nên số lượng xung và synapse dao động giữa các lần chạy. `stab.py`
có phần đa agent bị lỗi pickle khi deepcopy, được thay bằng `multi.py`.

## 6. Hạn chế

Chỉ chạy 2–3 episode, chưa chạy các mốc 25/100 episode, chưa chạy `pytest` (chưa cài), chưa có
regression test. Patch là bản thử, **chưa được review và chưa áp vào repo** (chưa có APR/G7).
