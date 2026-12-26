# INC-031 — `metrics.jsonl` Records `episode: 0` on Every Entry

| Field | Value |
|---|---|
| **Incident ID** | INC-031 |
| **Severity** | P1 – Silent data corruption (metrics are meaningless) |
| **Status** | OPEN – Root cause confirmed, fix pending |
| **Status** | ✅ RESOLVED – 2026-10-30 |
| **Reported** | 2026-10-25 |
| **Resolved** | 2026-10-30 |
| **Component** | `emotional-agent` / Theus v3.0.27 FSM execution pipeline |
| **Affected Files** | `p_advance_episode.py`, `p_log_metrics.py`, `theus/engine.py` (`execute_workflow`, `_update_ctx`) |
| **Affected Files** | `src/orchestrator/context.py`, `p_advance_episode.py`, `p_log_metrics.py`, `theus/engine.py` |
| **Linked** | INC-029 (context sync degradation), INC-030 (O(N²) commit CoW) |

---

## ✅ Resolution Summary

**Verification:** Full 60-episode run completed successfully.
`results/Optimization_Sanity_Check/metrics.jsonl` — 60 lines, episodes 0→59, all unique and sequential.

### True Root Cause (differs from initial hypothesis)

The primary cause was **NOT** `SupervisorProxy.items()` missing partial-CAS keys (that was a secondary issue).

**True root cause:** `pd.DataFrame.__eq__` returns a DataFrame, not a bool. When the Rust `infer_shadow_deltas()` in `theus/src/engine.rs` compares `ExperimentDefinition` objects via `rich_compare(Eq)`, calling `bool()` on the resulting DataFrame raises `ValueError`. Rust catches `Err(_) → false`, treating the objects as **always changed** — causing the entire `domain` dict (including stale `active_experiment_episode_idx=0` and `sig_episode_counter=0`) to be injected as a shadow delta on every process execution.

This polluted `build_pending_from_deltas()` with stale domain state, causing `_proxy_delta_exists()` to return `True` for `domain.sig_episode_counter` and `domain.active_experiment_episode_idx`, which silently **discarded** the return values from `advance_episode_index` instead of applying them.

### Fixes Applied

| Fix | File | Description |
|---|---|---|
| **Fix A** | `src/orchestrator/processes/p_log_metrics.py` | Fallback to `sig_episode_counter` if `active_experiment_episode_idx` is None |
| **Fix C** | `theus/theus/engine.py` (`_sync_registry_from_core`) | Use `dict(native_proxy)` instead of `native_proxy.items()` to materialise all CAS-merged keys |
| **Fix D** | `src/orchestrator/processes/p_advance_episode.py` | Move `register_physics_override("domain.sig_episode_counter", 31)` to module import time |
| **Fix (PRIMARY)** | `src/orchestrator/context.py` | Add `compare=False` to DataFrame and runtime fields in dataclasses to prevent `pd.DataFrame.__eq__` from triggering false shadow deltas in Rust `infer_shadow_deltas` |

#### Primary fix detail — `src/orchestrator/context.py`

```python
# ExperimentRun
result_data: pd.DataFrame = field(default_factory=pd.DataFrame, compare=False)

# ExperimentDefinition
aggregated_data: pd.DataFrame = field(default_factory=pd.DataFrame, compare=False)
runner: Any = field(default=None, repr=False, compare=False)

# OrchestratorDomainContext
event_bus: Any = field(default=None, compare=False)
```

---

## 1. Symptom

Every entry in `results/Optimization_Sanity_Check/metrics.jsonl` has `"episode": 0`, regardless of how many times the FSM loop iterates and how many times `advance_episode_index` is called.

```jsonl
{"episode": 0, "timestamp": "...", "metrics": {...}}
{"episode": 0, "timestamp": "...", "metrics": {...}}
...
```

---

## 2. Execution Flow Overview

```
run_experiments.py
  └─ TheusEngine.execute_workflow("orchestrator_flux.yaml")
       └─ [Rust] WorkflowEngine.execute(ctx, _sync_wrapper)
            ├─ _sync_wrapper("advance_episode_index")   ← increments sig_episode_counter
            │    ├─ engine.execute("advance_episode_index")
            │    │    └─ Transaction commit → Rust CAS bumps state version
            │    └─ _update_ctx()   ← re-reads Rust raw_data into ctx dict
            └─ _sync_wrapper("log_episode_metrics")     ← reads domain.active_experiment_episode_idx
                 └─ ctx.domain.active_experiment_episode_idx  = ???
```

---

## 3. Root Cause Analysis

### 3.1 The `_update_ctx` / `ctx` Snapshot Problem (PRIMARY CAUSE)

In [`engine.py:354-393`](file:///home/hoang/Demo/theus/theus/engine.py#L354-L393), `execute_workflow` builds a **plain Python dict** `ctx` that is passed to the Rust `WorkflowEngine.execute()`:

```python
ctx = {}

def _update_ctx():
    raw_data = self._core.state.data       # Rust state snapshot
    domain = raw_data["domain"]
    if isinstance(domain, dict):
        domain_copy = dict(domain)          # ← shallow copy of Rust proxy
    ...
    ctx["domain"] = domain_copy            # ← assigned into ctx dict

_update_ctx()   # called once before execution

def _sync_wrapper(name: str, **kwargs):
    res = self._run_process_sync(name, **kwargs)
    _update_ctx()                          # ← called AFTER each process
    return res
```

The `ctx` dict **passed to the Rust `WorkflowEngine`** at line 398 is passed **by reference as a Python dict object**. After Rust receives it, the Rust FSM evaluates conditions by reading from this same `ctx` dict. However:

**The critical problem is in `eval_condition` (fsm.rs:486-527):** The Rust code reads from the `ctx` PyDict to evaluate `while` loop conditions. But the **executor callback** (`_sync_wrapper`) correctly calls `_update_ctx()` after each process — which mutates `ctx["domain"]` in-place. This part works.

However, **processes read state via `ctx.domain` from the Python `OrchestratorSystemContext` object**, not from the `ctx` dict used for condition evaluation. The Python process receives its context from `TheusEngine.execute()`, which reconstructs context from `self._context` (the Pydantic/dataclass domain context). This is a completely separate object from the `ctx` dict.

### 3.2 The Context Sync Gap (SECONDARY CAUSE)

When `advance_episode_index` commits its delta:
```python
return {
    'domain.sig_episode_counter': new_sig_counter,
    'domain.active_experiment_episode_idx': new_idx_legacy   # ← this is the key
}
```

The engine at `engine.py:1199-1204` runs `tx.update(data=pending_data)`, which triggers Rust CAS. The Rust state version bumps. Then `_sync_registry_from_core()` is called.

In `_sync_registry_from_core()` ([engine.py:566-635](file:///home/hoang/Demo/theus/theus/engine.py#L566-L635)), the code **re-hydrates `self._context.domain`**:

```python
for field_name in ["domain", "domain_ctx", ...]:
    ...
    elif dataclasses.is_dataclass(curr_val):
        for f in dataclasses.fields(curr_val):
            if f.name in clean_proxy:
                incoming_val = clean_proxy[f.name]
                if incoming_val is None:
                    # ← SKIPS if None, keeps old value
                    ...
                    continue
                setattr(curr_val, f.name, incoming_val)
```

**The failure point**: `clean_proxy` is built from `raw_proxy = {k: v for k, v in native_proxy.items() ...}`. The Rust state stores dotted paths (e.g. `domain.active_experiment_episode_idx`) as **nested dict keys** only when the CAS delta rebuilds the full domain object. But if the Rust state stored `active_experiment_episode_idx` under the `domain` namespace sub-dict, then `native_proxy.items()` should expose it.

### 3.3 The `physics_override` Failure (TERTIARY CAUSE)

In `p_advance_episode.py:43-48`, the code attempts:

```python
theus_core.register_physics_override("domain.sig_episode_counter", 31)
```

This implies `sig_episode_counter` is likely classified as a `sig_*`-zone variable, which under Theus zone physics is **read-only or guarded** against write by default. The physics override is needed to allow the signal counter to be written. However:

1. This call happens **inside the process body** — after the snapshot has been taken for the transaction. If it succeeds, it only affects the **next** transaction.
2. `sig_*` zone variables are protected by the engine's zone physics. Without the override applying **before** the commit, the Rust CAS may silently drop the `sig_episode_counter` write.
3. More critically: **`active_experiment_episode_idx` is not a `sig_*` variable**, so it should not need a physics override. Yet it is also consistently 0.

### 3.4 The "Snapshot is Stale at Read Time" (CONFIRMED PRIMARY)

The clearest smoking gun is this sequence, confirmed by reading the code:

1. `log_episode_metrics` reads:
   ```python
   current_episode = getattr(ctx.domain, 'active_experiment_episode_idx', 0)
   ```
2. `ctx.domain` here refers to `OrchestratorSystemContext.domain` — the Python dataclass/Pydantic object attached to `self._context`.
3. When the Rust FSM calls `_sync_wrapper("log_episode_metrics")`, it does:
   ```
   _run_process_sync → engine.execute("log_episode_metrics")
   ```
4. Inside `engine.execute`, the process gets its context from `self._context` (the live Python engine context), NOT from the `ctx` dict.
5. The sync path `_sync_registry_from_core()` is triggered at `state` property access time (lazy). If `self._cached_state_ver` matches the current version, **it returns the stale cached view** without re-syncing:
   ```python
   if getattr(self, "_cached_state_ver", -1) == curr_ver and hasattr(self, "_cached_state_view"):
       return self._cached_state_view   # ← STALE RETURN
   ```

**But the version SHOULD have been bumped by the advance_episode commit.** So the cache invalidation should work. Let me re-examine...

### 3.5 CONFIRMED ROOT CAUSE: `OrchestratorSystemContext` is a Dataclass with Default `0`

The real failure:

1. `_sync_registry_from_core()` iterates `dataclasses.fields(curr_val)` and calls `setattr(curr_val, f.name, incoming_val)`.
2. `clean_proxy` comes from `{k: v for k, v in native_proxy.items() if not k.startswith("_")}`.
3. `native_proxy` is `data["domain"]` — the Rust-side **domain sub-dict**.
4. The Rust CAS delta was built with `pending_data = {"domain": {"active_experiment_episode_idx": 1}}` (a partial dict).
5. Rust performs a **deep merge** of this partial dict into the existing domain state. After merge, `data["domain"]["active_experiment_episode_idx"]` should be `1`.
6. **HOWEVER**: The `SupervisorProxy` or Rust dict proxy returned by `data["domain"]` may not behave identically to a plain Python dict. Its `.items()` method may only expose keys that were explicitly written in the **current snapshot**, not keys from prior commits.

The high-probability failure: **the Rust `SupervisorProxy` for `data["domain"]` returns only the keys from the initial state construction**, and the deep-merged sub-keys from partial CAS commits are not visible through `.items()` unless the full domain dict was replaced.

---

## 4. Evidence Summary

| Evidence | Observation |
|---|---|
| `metrics.jsonl` | All entries: `"episode": 0` |
| `p_advance_episode.py:24` | `new_idx_legacy = current_idx_legacy + 1` — logic is correct |
| `p_advance_episode.py:51-54` | Returns `{'domain.active_experiment_episode_idx': new_idx_legacy}` — correct |
| `engine.py:967` | `pending_data = tx.build_pending_from_deltas()` — delta capture correct |
| `engine.py:1204` | `tx.update(data=pending_data)` — commit issued correctly |
| `engine.py:566-635` | `_sync_registry_from_core` iterates `native_proxy.items()` — **may miss partial CAS sub-keys** |
| `p_log_metrics.py:28` | `getattr(ctx.domain, 'active_experiment_episode_idx', 0)` — reads from dataclass |
| `p_advance_episode.py:43-48` | `register_physics_override` called inside process body — too late for current tx |

---

## 5. Reproduction Path

```bash
cd /home/hoang/Demo/emotional-agent
source .venv/bin/activate
python run_experiments.py --config experiments_sanity.json
# Observe: results/Optimization_Sanity_Check/metrics.jsonl
# All episodes will be 0
```

---

## 6. Proposed Fixes

### Fix A — Explicit Read-back After Commit (Minimal, High Confidence)

In `p_log_metrics.py`, instead of relying on `ctx.domain.active_experiment_episode_idx` (the potentially-stale dataclass field), read directly from the engine's raw Rust state:

```python
# p_log_metrics.py — BEFORE:
current_episode = getattr(ctx.domain, 'active_experiment_episode_idx', 0)

# p_log_metrics.py — AFTER:
# Prefer sig_episode_counter (written by advance_episode_index) as it reflects
# the committed Rust state more reliably than the dataclass field.
current_episode = getattr(ctx.domain, 'sig_episode_counter', None)
if current_episode is None:
    current_episode = getattr(ctx.domain, 'active_experiment_episode_idx', 0)
```

> [!NOTE]
> This only works if `sig_episode_counter` survives the sync. If the physics zone blocks its propagation, this alone is insufficient.

### Fix B — Force `_sync_registry_from_core` Before Process Read (Correct)

In `TheusEngine.execute()`, before invoking the process function, force a full re-sync from Rust core, bypassing the version-based cache:

```python
# engine.py — inside execute(), before calling func(ctx)
object.__setattr__(self, "_cached_state_ver", -1)   # Invalidate cache
self._sync_registry_from_core()
```

> [!WARNING]
> This may introduce performance overhead if called on every process execution in a hot loop.

### Fix C — Rewrite `_sync_registry_from_core` to use `to_dict()` (Robust)

The core issue is that `native_proxy.items()` may not surface all keys after partial CAS merges. Rewrite the sync to use a full `to_dict()` snapshot:

```python
# engine.py:_sync_registry_from_core — CHANGE:
# raw_proxy = {k: v for k, v in native_proxy.items() ...}
# TO:
raw_proxy = dict(native_proxy)   # or native_proxy.to_dict() if available
```

> [!IMPORTANT]
> This is the **recommended fix**. The `to_dict()` / `dict()` conversion ensures all keys committed via partial CAS merges are visible. The concern about `to_dict()` causing false proxy conflicts (noted in engine.py:1161-1165) applies only to `pending_data` construction, NOT to the context sync path.

### Fix D — Move `register_physics_override` Outside Process Body

`theus_core.register_physics_override("domain.sig_episode_counter", 31)` must be called during **engine initialization**, not inside the process function, to ensure it applies before the first transaction commits to `sig_episode_counter`.

```python
# In run_experiments.py or engine setup:
import theus_core
theus_core.register_physics_override("domain.sig_episode_counter", 31)
```

---

## 7. Recommended Fix Priority

| Fix | Effort | Risk | Recommended Order |
|---|---|---|---|
| **Fix D** (physics override timing) | Trivial | None | **1st** |
| **Fix C** (`to_dict()` in context sync) | Small | Low | **2nd** |
| **Fix B** (cache invalidation) | Small | Medium (perf) | **3rd** |
| **Fix A** (sig_counter fallback) | Trivial | Low | Workaround only |

---

## 8. Action Items

- [ ] **@theus-team**: Investigate whether `SupervisorProxy.items()` returns all merged keys after partial CAS — this is the critical diagnostic question for Fix C.
- [ ] **@emotional-agent**: Apply Fix D immediately (move `register_physics_override` to initialization).
- [ ] **@theus-team**: Apply Fix C to `_sync_registry_from_core`, add a regression test: "after committing a partial domain dict, all committed keys must be visible through `_sync_registry_from_core`."
- [ ] **@theus-team**: Consider adding a test for INC-031 to the existing test suite under `tests/test_context_sync.py`.
- [ ] Add a debug log line in `_sync_registry_from_core` that prints `len(clean_proxy)` and `clean_proxy.keys()` to verify which keys are being synced.

---

## 9. Relationship to Other Incidents

| Incident | Relationship |
|---|---|
| **INC-029** (v7 post-fix analysis) | Context sync degradation — same `_sync_registry_from_core` code path is fragile |
| **INC-030** (O(N²) commit CoW) | Unrelated to this episode bug, but using `to_dict()` in Fix C must not reintroduce the O(N) CoW that INC-030 fixed in the commit path |

> [!CAUTION]
> Fix C (`to_dict()` in context sync) is safe because `_sync_registry_from_core` is a **read-only sync path** — it does not feed into `pending_data` for CAS. The O(N²) risk from INC-030 applies exclusively to the `build_pending_from_deltas → CAS` commit path.
