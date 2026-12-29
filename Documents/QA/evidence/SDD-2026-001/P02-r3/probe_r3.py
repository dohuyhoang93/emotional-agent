"""P02 run 003: AC của REQ r3 đạt/không trên hành vi hiện tại. Chạy với cwd là BẢN SAO repo.

Vá trong bộ nhớ (INC-032; nối vector SNN sang RL), không sửa mã nguồn.
"""
import contextlib, io, os, sys
sys.path.insert(0, os.getcwd())
import numpy as np
from theus.engine import TheusEngine

@contextlib.contextmanager
def edit(self):
    v = self._core.state.version
    yield self._context
    self._core.compare_and_swap(v, self._context.to_dict())
TheusEngine.edit = edit

import src.processes.snn_composite_theus as comp
import src.processes.agent_step_pipeline as pipe
log = {"state": [], "emo": [], "nov": [], "damp": 0, "veto": 0, "solid": 0.0}
orig_enc = comp._encode_emotion_vector_impl
def enc(ctx):
    d = orig_enc(ctx)
    for k, v in d.items(): setattr(ctx.domain_ctx, k, v)
    log["state"].append(d["heavy_snn_state_vector"].numpy().copy())
    log["emo"].append(d["heavy_snn_emotion_vector"].numpy().copy())
    return d
comp._encode_emotion_vector_impl = enc
orig_nov = pipe.compute_intrinsic_reward_snn
def nov(ctx):
    d = orig_nov(ctx)
    log["nov"].append(d["intrinsic_reward"])
    return d
pipe.compute_intrinsic_reward_snn = nov

import run_experiments
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", "4", "--headless"])
S, Em, N = np.array(log["state"]), np.array(log["emo"]), np.array(log["nov"])
n = len(S) // 4
for i in range(4):
    s, e, v = S[i*n:(i+1)*n], Em[i*n:(i+1)*n], N[i*n:(i+1)*n]
    ch = lambda a: float(np.mean(np.any(a[1:] != a[:-1], axis=1)))
    d = np.linalg.norm(np.diff(s, axis=0), axis=1)
    print(f"ep{i}: state đổi ở {ch(s):.0%} số step (khoảng cách trung vị {np.median(d):.2e}); emotion đổi ở {ch(e):.0%}; "
          f"novelty min/max={v.min():.6f}/{v.max():.6f} std={v.std():.2e}")
