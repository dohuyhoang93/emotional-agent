---
id: INC-032
namespace: emotional-agent
title: TheusEngine.edit() Silent Write Rollback — Dead RL Learning Signal
area: agents / core-interop
severity: critical
introduced_in: Theus v3.0.27 (edit() reads state.version after yield)
discovered_in: v2.1.0
fixed_in: null (proposed patch — not yet applied)
status: open
related:
  - INC-031 (context sync path shared the same _sync_registry_from_core)
  - Theus INC-030 (context commit performance)
---

# INC-032: TheusEngine.edit() Silent Write Rollback — Dead RL Learning Signal

> [!CAUTION]
> **Status: OPEN.** Bản vá mới được kiểm chứng bằng thực nghiệm (monkeypatch), **chưa** được áp vào
> `../theus/theus/engine.py`. Mọi kết quả thí nghiệm chạy trên Theus 3.0.27 nguyên bản đều có
> `avg_reward = 0.0` và tín hiệu học RL bị vô hiệu — không được dùng để đánh giá khoa học.

## Summary

Sau khi chạy sanity check (`python run_experiments.py --config experiments_sanity.json
--max-episodes 5 --headless`), pipeline kết thúc sạch (exit 0, không exception, `final_report`
không chứa `"LỖI"`), **nhưng toàn bộ dữ liệu học là giả**:

| Chỉ số | Giá trị quan sát | Kỳ vọng |
|--------|------------------|---------|
| `avg_reward` | `0.0` ở cả 5 episode | âm (wall_penalty = −0.5, step_penalty = −0.1) |
| `avg_wall_hit_count` | 33 – 44 | phải tạo reward âm tương ứng |
| `debug_q_table_size` | `0` | tăng dần |
| `neural_loss` | không xuất hiện trong metrics | phải có sau mỗi step |

Nguyên nhân: `TheusEngine.edit()` **âm thầm hủy mọi ghi** vào context và **rollback** context về
trạng thái đã commit trong Rust Core. Vì `RLAgent` dùng `engine.edit()` làm cơ chế ghi trạng thái
duy nhất (reset, observation, reward), tín hiệu học của toàn bộ hệ RL bị cắt đứt.

## Background

`Theus` v3 tách state thành hai nửa: **Rust Core** (nguồn sự thật, versioned) và **Python Context**
(dataclass sống, được "Zero-Copy Link" bằng `object.__setattr__(ctx, "_state", core.state)`).
`engine.edit()` là "Safe Zone" chính thức để tầng ứng dụng ghi trực tiếp vào Python Context rồi
đồng bộ ngược (blind batch update) sang Rust Core — được `AGENTS.md` § Conventions #2 chỉ định:

```python
with engine.edit():
    ctx.domain.heavy_gated_network = network
```

Trong `emotional-agent`, 6 call-site trong `src/agents/rl_agent.py` phụ thuộc hoàn toàn vào API này:

| Dòng | Vị trí | Vai trò |
|------|--------|---------|
| 93 | `__init__` | inject `heavy_gated_network`, `heavy_gated_optimizer` |
| 144 | `__init__` (recorder) | `recorder_config`, `heavy_recorder_buffer` |
| 158 | `__init__` (recorder off) | `recorder_config = None` |
| 225 | `reset()` | `current_observation`, `previous_observation`, `current_step`, `last_reward`, `last_action` |
| 298 | `step()` | `env_adapter` |
| 326 | `observe_reward_and_learn()` | `previous_observation`, `current_observation`, `last_reward` ⟵ **tín hiệu học** |

Ngoài ra `run_experiments.py` cũng dùng `engine.edit()` cho pha khởi tạo.

## What Went Wrong

### 1. Cơ chế lỗi (Micro)

`TheusEngine.edit()` (`theus/theus/engine.py:1395`) lấy version **sau** khi khối `with` đã ghi, và
lấy qua property `self.state`:

```python
yield self._context                      # người dùng ghi vào context tại đây

current_ver = self.state.version         # ← property `state` (dòng 448) gọi
                                         #   _sync_registry_from_core()
updates = self._context.to_dict()        # ← context đã bị rehydrate từ core = giá trị CŨ
self._core.compare_and_swap(current_ver, updates)   # ← commit chính giá trị cũ
```

`TheusEngine.state` (dòng 435–460) được thiết kế như **read path**: mỗi lần đọc, nó đồng bộ
Python Context từ Rust Core và cache theo version. Hệ quả: ngay khi `edit()` đọc `self.state.version`,
toàn bộ thay đổi chưa commit bị ghi đè bằng snapshot cũ, rồi chính snapshot đó được CAS trở lại core.
Version vẫn tăng ⇒ **không có cảnh báo, không exception, không log**.

### 2. Bằng chứng thực nghiệm (Repro)

Chạy trên một `FSMExperimentRunner` thật (cấu hình `experiments_sanity.json`):

```python
# A. Ghi qua engine.edit()
with eng.edit():
    agent.domain_ctx.last_reward = {'extrinsic': -7.7, 'intrinsic': 0.0, 'total': -7.7}

# Kết quả:
#   python.value  = {'extrinsic': 0.0, 'intrinsic': 0.0}   ← bị rollback
#   core.value    = {'extrinsic': 0.0, 'intrinsic': 0.0}
#   version       = 3 → 4                                  ← vẫn tăng
```

Cùng hiện tượng với `current_episode = 42` → `0`, `last_action = 9` → `-1`. Ghi trực tiếp **ngoài**
`edit()` thì persist bình thường (không phải lỗi của context/dataclass).

Stack trace tại thời điểm rollback xác nhận thủ phạm:

```
File ".../contextlib.py", line 148, in __exit__
    next(self.gen)
File ".../theus/engine.py", line 1416, in edit
    current_ver = self.state.version
File ".../theus/engine.py", line 448, in state
    synced = self._sync_registry_from_core()
```

### 3. Chuỗi domino tới tín hiệu học

```
agent.observe_reward_and_learn(extrinsic=-0.5, next_obs)
  └─ with engine.edit(): domain_ctx.last_reward = {'extrinsic': -0.5, ...}   ← bị rollback
  └─ combine_rewards(ctx)  đọc last_reward = {'extrinsic': 0.0} (CŨ)
       ⇒ total_reward = extrinsic + w1·novelty + w2·|td|
                      = 0.0 + intrinsic
  └─ update_q_learning(ctx)  đọc previous_observation = None / giá trị cũ  ⇒ skip
  └─ episode_metrics['total_reward'] += 0.0   ⇒ avg_reward = 0.0
```

Đo trực tiếp 300 bước của một episode (trước khi vá):

```
step 1: env_reward=-0.5  last_reward={'extrinsic': 0.0, ...}  ep_total=0.0  ext_total=-0.5
...
step 300: episode_metrics = {'total_reward': 0.0, 'extrinsic_reward_total': -50.2, 'steps': 300}
```

`extrinsic_reward_total` (−50.2) được cộng dồn **ngoài** context nên vẫn đúng; `total_reward`
(qua `combine_rewards`) bị chặn bởi rollback nên bằng 0.

### 4. Bản vá đã kiểm chứng (chưa áp dụng)

Chỉ cần lấy version **trước** `yield` và không đi qua property `state`:

```python
@contextmanager
def edit(self):
    current_ver = self._core.state.version      # capture TRƯỚC khi mutate, không sync
    yield self._context

    if hasattr(self, "_core"):
        try:
            updates = self._context.to_dict()
            self._core.compare_and_swap(current_ver, updates)
        except Exception as e:
            print(f"WARNING: engine.edit() failed to sync to Rust Core: {e}")
```

Kết quả khi monkeypatch đúng bản vá trên, cùng episode 300 bước:

| Chỉ số | Trước vá | Sau vá |
|--------|----------|--------|
| `avg_reward` | `0.0` | `-39.79` |
| `extrinsic_reward_total` | `-49.40` | `-49.40` |
| `intrinsic_reward_total` | `0.0` | `+9.61` |
| `engine.edit()` write | rollback | persist (python + core đồng bộ) |

## Impact

- **Critical — chất lượng nghiên cứu:** mọi thí nghiệm chạy trên Theus 3.0.27 nguyên bản đều học
  trên reward = 0; kết quả "agent không học được" trong lịch sử có thể là artefact của lỗi này.
- **RL/SNN:** Q-table rỗng, neural loss không được tính, intrinsic reward không bao giờ được kích hoạt.
- **Episode lifecycle:** `reset()` là no-op với các field context (observation, step counter) — agent
  bước vào episode mới với quan sát/counter của episode trước (trạng thái không nhất quán, dù bị che
  bởi việc pipeline ghi đè observation ở mỗi step).
- **Heavy Zone:** `heavy_gated_network` inject qua `edit()` không nằm trong core state (vẫn chạy được
  nhờ tham chiếu Python `self.gated_network`, nhưng checkpoint/restore dựa vào state sẽ thiếu).
- **Không phát hiện được bằng CI hiện tại:** mọi bất biến "không crash" đều pass.

## Root Cause

- **Micro (Code):** `edit()` trộn read-path (`self.state`, có side effect sync) vào write-path, và
  đọc version sau khi mutate thay vì trước.
- **Macro (API Contract):** `engine.state` được thiết kế là read-only view nhưng lại có tác dụng phụ
  phá hủy trạng thái chưa commit. Không có cờ "dirty"/"pending" để phân biệt "context mới hơn core"
  với "context cũ hơn core". Mọi code path gọi `self.state` sau khi ghi tay đều gặp lỗi tương tự.
- **Silent failure:** CAS "thành công" với dữ liệu cũ nên không có tín hiệu lỗi nào (liên quan
  Theus `INC-032_silent_exception_swallowing`).

## Resolution

**Chưa áp dụng.** Hai hướng, cần quyết định:

1. **Sửa upstream `../theus/theus/engine.py`** (khuyến nghị — sửa gốc, mọi project dùng Theus đều
   được lợi): capture version trước `yield`, không gọi `self.state` trong `edit()`.
2. **Workaround trong `emotional-agent`**: shim `engine.edit` tại lớp khởi tạo agent
   (`src/core/engine_compat.py`), kèm comment trỏ về INC này.

Bất kể hướng nào, cần thêm **assertion hồi quy**:

```python
with engine.edit():
    ctx.domain_ctx.current_episode = 42
assert ctx.domain_ctx.current_episode == 42          # Python side
assert core.state.data['domain']['current_episode'] == 42   # Rust side
```

## Related Findings (nên tách ticket riêng)

1. **`p_aggregate_results.py` — sai POP output contract.** Khai báo `outputs=['domain']` nhưng trả
   `{'domain.experiments': experiments}`. Bộ map output của Theus (`engine.py:1079-1112`) kiểm tra
   `out_key in result` / `leaf in result`; cả hai đều False ⇒ `is_map=False`, `len(outputs)==1` ⇒
   gán nguyên dict vào path `domain`. Kết quả: `domain.experiments` **không** được commit, và một key
   rác `domain.experiments` bị merge vào `domain`.
   Hệ quả quan sát được: dù đã load 65 episode, `p_plot_results` và `p_analyze_data` đều báo
   "No data for experiment" / "No aggregated data".
   **Fix:** `outputs=['domain.experiments']` và trả list mới (Delta Return Pattern, INC-030) thay vì
   mutate `exp_def.aggregated_data` tại chỗ.

2. **`metrics.jsonl` tích lũy qua các run.** Run sanity mới append episode 0–4 vào file cũ 60 episode
   ⇒ 65 dòng, 60 unique, episode 0–4 bị trùng. Dedup trong `p_log_metrics` chỉ dựa trên
   `metrics_history` in-memory nên không thấy bản ghi trên đĩa.
   **Fix:** rotate/truncate `metrics.jsonl` khi `initialize_active_experiment`, hoặc dedupe theo
   `episode` (giữ bản ghi cuối) trong `aggregate_results`.

## Lessons Learned

1. **"Exit 0" không phải bằng chứng đúng.** Sanity check phải assert **bất biến ngữ nghĩa**
   (`avg_reward != 0` khi có wall/step penalty, `q_table_size` tăng), không chỉ "không exception".
2. **Read-path không được có side effect phá hủy.** Property `state` đang vừa đọc vừa rehydrate; mọi
   API ghi phải lấy version từ nguồn thuần (`self._core.state.version`).
3. **Silent rollback nguy hiểm hơn crash.** Cần test hồi quy cho `edit()` trong CI của cả hai repo.
4. Đã có `scripts/legacy_trash/repro_edit_check.py` từ trước — nên **nâng cấp nó thành test thật**
   (`tests/test_engine_edit_contract.py`) thay vì để trong thư mục legacy.

## Reproduction

```bash
# 1. Chạy sanity
python run_experiments.py --config experiments_sanity.json --max-episodes 5 --headless
# 2. Kiểm tra dữ liệu
python - <<'EOF'
import json
rows = [json.loads(l) for l in open('results/Optimization_Sanity_Check/metrics.jsonl') if l.strip()]
print([ (r['episode'], r['metrics']['avg_reward'], r['metrics']['avg_wall_hit_count']) for r in rows[-5:] ])
EOF
# → avg_reward == 0.0 dù avg_wall_hit_count > 0  ⇒ INC-032
```
