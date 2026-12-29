"""P02 r2: đo các mắt xích REQ r2 bỏ sót. Chạy với cwd là BẢN SAO repo (pipeline ghi results/, logs/).

    PYTHONPATH=<theus>:. python probe_gaps.py
Mọi bản vá chỉ nằm trong bộ nhớ: (1) vá INC-032; (2) nối vector cảm xúc/trạng thái SNN sang RL (giả lập FR-08).
Không sửa mã nguồn.
"""
import contextlib, io, json, os, sys
sys.path.insert(0, os.getcwd())
import numpy as np, torch
from theus.engine import TheusEngine

@contextlib.contextmanager
def edit(self):
    v = self._core.state.version
    yield self._context
    self._core.compare_and_swap(v, self._context.to_dict())
TheusEngine.edit = edit

import src.processes.snn_composite_theus as comp
import src.models.gated_integration as gi

log = {"emo": [], "nstate": [], "fired_frac": [], "sel": [], "upd": [], "terminal_updates": 0}
orig_enc = comp._encode_emotion_vector_impl
def enc(ctx):
    d = orig_enc(ctx)
    if d:                                   # giả lập FR-08: ghi delta vào RL domain
        for k, v in d.items(): setattr(ctx.domain_ctx, k, v)
        log["emo"].append(d["heavy_snn_emotion_vector"].numpy().copy())
        log["nstate"].append(d["heavy_snn_state_vector"].numpy().copy())
        ns = ctx.domain_ctx.snn_context.domain_ctx.neurons
        log["fired_frac"].append(sum(n.fire_count > 0 for n in ns) / len(ns))
comp._encode_emotion_vector_impl = enc
orig_fwd = gi.GatedIntegrationNetwork.forward
phase = []
def fwd(self, o, e, s):
    phase.append((o.detach().clone(), e.detach().clone(), torch.is_grad_enabled()))
    return orig_fwd(self, o, e, s)
gi.GatedIntegrationNetwork.forward = fwd

import run_experiments
from src.orchestrator.runtime_registry import get_runner
import src.coordination.multi_agent_coordinator as mac

protos0 = {}
orig_init = mac.MultiAgentCoordinator.__init__
def init(self, *a, **k):
    orig_init(self, *a, **k)
    protos0["p"] = np.array([n.prototype_vector for n in self.agents[0].snn_ctx.domain_ctx.neurons])
mac.MultiAgentCoordinator.__init__ = init

buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", "4", "--headless"])
runner = get_runner("Optimization_Sanity_Check")
agent = runner.coordinator.agents[0]
rl, snn = agent.domain_ctx, agent.snn_ctx.domain_ctx

def cos_to_prev(a):
    return [float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9)) for x, y in zip(a[:-1], a[1:])]
E = np.array(log["emo"]); n = len(E) // 4
for i in range(4):
    seg = E[i*n:(i+1)*n]; ss = np.array(log["nstate"][i*n:(i+1)*n])
    print(f"ep{i}: emotion mean-cos-step={np.mean(cos_to_prev(seg)):.5f} max|dim std|={seg.std(0).max():.5f} "
          f"fired_frac_end={log['fired_frac'][(i+1)*n-1]:.2f} snn_state std-over-time={ss.std(0).mean():.5f} mean={ss.mean():.4f}")

# Emotion vector dùng khi chọn hành động a_t so với emotion dùng khi cập nhật Q(s_t,a_t)
sel = [p for p in phase if not p[2]]          # no_grad forwards: select + target
upd = [p for p in phase if p[2]]              # grad forwards: q(s_t)
selmap = {}
for o, e, _ in sel: selmap.setdefault(o.numpy().tobytes(), []).append(e.numpy())
same = diff = 0
prev_sel_e = None
# forward order per step: select(no_grad) -> q(prev)(grad) -> target(no_grad)
for i, (o, e, g) in enumerate(phase):
    if g:
        j = i - 1
        while j >= 0 and not (not phase[j][2] and torch.equal(phase[j][0], o)): j -= 1
        if j >= 0:
            if torch.allclose(phase[j][1], e, atol=1e-7): same += 1
            else: diff += 1
sat = next(i for i, f in enumerate(log["fired_frac"]) if f >= max(log["fired_frac"]))
last_change = max(i for i, (x, y) in enumerate(zip(E[:-1], E[1:])) if not np.allclose(x, y, atol=1e-6)) + 1
print(f"tập nơ-ron 'từng bắn' đạt cực đại ({max(log['fired_frac']):.2f}) tại step {sat}; vector cảm xúc đổi lần cuối ở step {last_change}/{len(E)}; avg_reward trong SNN metrics: {'avg_reward' in snn.metrics}")
print(f"Q-update input: emotion giống lúc chọn hành động={same}, khác={diff}")
p1 = np.array([x.prototype_vector for x in snn.neurons])
print(f"prototype max abs change after 4 episodes: {np.abs(p1 - protos0['p']).max():.2e} (clustering_rate khai báo)")
print(f"runner.config sleep_duration dùng={runner.config.get('sleep_duration', 100)} khai báo={runner.config['snn_config']['sleep_duration']}; "
      f"checkpoint_freq dùng={runner.config.get('checkpoint_freq', 50)} khai báo={runner.config['snn_config']['checkpoint_freq']}")
print(f"discount_factor={runner.config['discount_factor']} learning_rate={runner.config['learning_rate']} optimizer lr={rl.heavy_gated_optimizer.param_groups[0]['lr']}")
