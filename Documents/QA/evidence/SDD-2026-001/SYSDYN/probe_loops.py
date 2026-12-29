"""Đo các vòng phản hồi. Chạy với cwd = BẢN SAO repo (đã vá để nối dây, trừ arm 'stock').
    python probe_loops.py --arm wired|no_dopamine|stock|no_input|no_recurrence|random_dopamine --seed S --episodes N --out file.json
"""
import argparse, contextlib, io, json, os, sys, random
sys.path.insert(0, os.getcwd())
import numpy as np, torch
from theus.engine import TheusEngine
ap = argparse.ArgumentParser()
for a, d in (("--arm", "wired"), ("--seed", 0), ("--episodes", 8), ("--out", "out.json")):
    ap.add_argument(a, default=d, type=type(d))
A = ap.parse_args()
random.seed(A.seed); np.random.seed(A.seed); torch.manual_seed(A.seed); torch.set_num_threads(1)

@contextlib.contextmanager
def edit(self):                       # vá INC-032 trong bộ nhớ (cả arm stock, để phía sau đo được)
    v = self._core.state.version
    yield self._context
    self._core.compare_and_swap(v, self._context.to_dict())
TheusEngine.edit = edit

import src.processes.snn_composite_theus as comp
import src.processes.agent_step_pipeline as pipe
from src.agents.rl_agent import RLAgent

thr_push, calls = {}, {}
def wrap(mod, name, label):
    f = getattr(mod, name)
    def g(ctx, *a, **k):
        sc = ctx.domain_ctx.snn_context.domain_ctx
        t = sc.heavy_tensors
        before = np.array(t["thresholds"]) if "thresholds" in t else None
        out = f(ctx, *a, **k)
        if before is not None and "thresholds" in sc.heavy_tensors:
            d = np.array(sc.heavy_tensors["thresholds"]) - before
            x = thr_push.setdefault(label, [0.0, 0.0]); x[0] += float(d.mean()); x[1] += float(np.abs(d).mean())
            calls[label] = calls.get(label, 0) + 1
        return out
    setattr(mod, name, g)
for n in ("_hysteria_impl", "_homeostasis_impl", "_meta_homeostasis_impl"):
    wrap(comp, n, "composite." + n)
for n in ("restore_snn_attention", "modulate_snn_attention", "process_homeostasis", "process_meta_homeostasis_fixed"):
    wrap(pipe, n, "pipeline." + n)

if A.arm == "no_dopamine":            # cắt cạnh critic -> STDP
    orig_stdp = comp._stdp_3factor_impl
    def stdp(ctx):
        keep = ctx.domain_ctx.td_error
        ctx.domain_ctx.td_error = 0.0
        try: orig_stdp(ctx)
        finally: ctx.domain_ctx.td_error = keep
    comp._stdp_3factor_impl = stdp

if A.arm == "no_input":               # cắt môi trường -> SNN
    orig_enc = comp._encode_state_to_spikes_impl
    def enc(ctx):
        obs = ctx.domain_ctx.current_observation
        ctx.domain_ctx.current_observation = dict(obs, sensor_vector=np.zeros_like(obs["sensor_vector"]))
        try: orig_enc(ctx)
        finally: ctx.domain_ctx.current_observation = obs
    comp._encode_state_to_spikes_impl = enc
if A.arm == "no_recurrence":          # cắt xung -> synapse -> điện thế
    orig_int = comp._integrate_impl
    def integ(ctx, sync=True):
        t = ctx.domain_ctx.snn_context.domain_ctx.heavy_tensors
        keep = np.array(t["weights"]); t["weights"][:] = 0
        try: orig_int(ctx, sync=sync)
        finally: t["weights"][:] = keep
    comp._integrate_impl = integ
if A.arm == "random_dopamine":        # thay TD error bằng nhiễu cùng cỡ, không liên quan hành vi
    orig_stdp2 = comp._stdp_3factor_impl
    rng = np.random.default_rng(A.seed + 100)
    def stdp_r(ctx):
        keep = ctx.domain_ctx.td_error
        ctx.domain_ctx.td_error = float(rng.normal(0, 0.18))
        try: orig_stdp2(ctx)
        finally: ctx.domain_ctx.td_error = keep
    comp._stdp_3factor_impl = stdp_r

log, effective, last = [], {}, {}
orig_learn = RLAgent.observe_reward_and_learn
def learn(self, r, obs):
    d, s = self.domain_ctx, self.snn_ctx.domain_ctx
    if not effective:
        g = self.snn_ctx.global_ctx
        for k in ("target_fire_rate", "input_amplification_factor", "homeostasis_rate", "threshold_min",
                  "threshold_max", "initial_threshold", "dopamine_learning_rate", "darwinism_interval",
                  "use_lateral_inhibition", "ticks_per_step", "num_neurons"):
            effective[k] = getattr(g, k, None)
        effective["exploration_rate"] = d.current_exploration_rate
    x = np.asarray(d.current_observation["sensor_vector"], float)   # quan sát đã dùng để tạo vector SNN
    emo = None if d.heavy_snn_emotion_vector is None else d.heavy_snn_emotion_vector.numpy().copy()
    st = None if d.heavy_snn_state_vector is None else d.heavy_snn_state_vector.numpy().copy()
    orig_learn(self, r, obs)
    last["s"] = s
    w = s.heavy_tensors["weights"] if "weights" in s.heavy_tensors else None
    rew = d.last_reward
    log.append(dict(td=float(d.td_error), ext=float(r), intr=float(rew.get("intrinsic", 0)),
        nov=float(rew.get("intrinsic_novelty", 0)), fired=int(s.metrics.get("fired_count", 0)),
        thr=float(np.mean(s.heavy_tensors["thresholds"])), syn=len(s.synapses),
        w=float(np.mean([w[a.pre_neuron_id, a.post_neuron_id] for a in s.synapses])) if w is not None and s.synapses else 0.0,
        _emo=emo, _st=st, _obs=x))
RLAgent.observe_reward_and_learn = learn

import run_experiments
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", str(A.episodes), "--headless"])

def col(k): return np.array([x[k] for x in log])
td, ext, intr = col("td"), col("ext"), col("intr")
res = dict(arm=A.arm, seed=A.seed, steps=len(log), effective=effective,
    reward=dict(ext_mean=ext.mean(), intr_mean=intr.mean(), novelty_mean=col("nov").mean(),
                frac_intr_offsets_step=float(((ext < 0) & (ext + intr > 0)).mean())),
    td=dict(mean=td.mean(), frac_negative=float((td < 0).mean()), abs_mean=np.abs(td).mean()),
    net=dict(syn=[int(col("syn")[i]) for i in range(0, len(log), 300)] + [int(col("syn")[-1])],
             w_mean=[round(float(col("w")[i]), 3) for i in range(0, len(log), 300)],
             fired_per_step=col("fired").mean(), thr_mean=col("thr").mean()),
    thr_push={k: dict(calls=calls[k], net=v[0], gross=v[1]) for k, v in thr_push.items()})
for key in ("_st", "_emo"):
    if log and all(x[key] is not None for x in log):
        V = np.stack([x[key] for x in log]); O = np.stack([x["_obs"] for x in log])
        def cos(lag):
            a, b = V[:-lag], V[lag:]
            return float(np.mean((a*b).sum(1) / (np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1) + 1e-9)))
        def r2(X, y):                       # ridge, học 70% đầu, đo 30% cuối
            n = int(.7*len(y)); mu, sd = X[:n].mean(0), X[:n].std(0) + 1e-8
            Z = np.c_[(X-mu)/sd, np.ones(len(X))]
            W = np.linalg.solve(Z[:n].T @ Z[:n] + 10*np.eye(Z.shape[1]), Z[:n].T @ y[:n])
            return float(1 - ((y[n:] - Z[n:] @ W)**2).sum() / (((y[n:] - y[n:].mean(0))**2).sum() + 1e-9))
        P = np.tanh(O @ np.random.default_rng(0).normal(0, 1, (O.shape[1], V.shape[1])))   # đối chứng dương
        res["control_random_projection"] = dict(r2_position=r2(P, O[:, :2]), r2_walls8=r2(P, O[:, 2:10]))
        res["signal" + key] = dict(cos_lag1=cos(1), cos_lag50=cos(50), r2_position=r2(V, O[:, :2]), r2_walls8=r2(V, O[:, 2:10]))
q = np.array([n.fire_count for n in last["s"].neurons]) / len(log)
res["neuron_rate"] = dict(min=q.min(), p10=np.quantile(q,.1), median=np.median(q), max=q.max(), ceiling=0.2)
json.dump(res, open(A.out, "w"), indent=1, default=float)
