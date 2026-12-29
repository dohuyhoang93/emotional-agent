"""Đo trạng thái từng cơ chế học. Chạy với cwd là BẢN SAO repo (pipeline ghi results/, logs/).

    python measure_learning_state.py [--patch-edit] [--episodes N]
--patch-edit: vá INC-032 trong bộ nhớ để đo được các tầng phía sau. Không sửa mã nguồn.
"""
import argparse, contextlib, io, json, os, sys
sys.path.insert(0, os.getcwd())
import numpy as np
from theus.engine import TheusEngine

ap = argparse.ArgumentParser()
ap.add_argument("--patch-edit", action="store_true")
ap.add_argument("--episodes", type=int, default=3)
args = ap.parse_args()

if args.patch_edit:
    @contextlib.contextmanager
    def edit(self):
        version = self._core.state.version
        yield self._context
        self._core.compare_and_swap(version, self._context.to_dict())
    TheusEngine.edit = edit

import src.processes.snn_composite_theus as comp
stat = {"spikes_fired": 0, "stdp_calls": 0, "max_eligibility_trace": 0.0}
orig_stdp, orig_fire = comp._stdp_3factor_impl, comp._fire_impl
def stdp(ctx):
    orig_stdp(ctx)
    stat["stdp_calls"] += 1
    t = ctx.domain_ctx.snn_context.domain_ctx.heavy_tensors
    if "_fast_traces" in t:
        stat["max_eligibility_trace"] = max(stat["max_eligibility_trace"], float(np.abs(t["_fast_traces"]).max(initial=0)))
def fire(ctx, sync=True):
    out = orig_fire(ctx, sync=sync)
    stat["spikes_fired"] += ctx.domain_ctx.snn_context.domain_ctx.metrics.get("fired_count", 0)
    return out
comp._stdp_3factor_impl, comp._fire_impl = stdp, fire

import run_experiments
from src.orchestrator.runtime_registry import get_runner
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", str(args.episodes), "--headless"])
agent = get_runner("Optimization_Sanity_Check").coordinator.agents[0]
rl, snn = agent.domain_ctx, agent.snn_ctx.domain_ctx
emo = rl.heavy_snn_emotion_vector
out = dict(stat)
out.update({
    "patch_edit": args.patch_edit, "episodes": args.episodes,
    "last_episode_total_reward": agent.episode_metrics["total_reward"],
    "neural_loss": rl.metrics.get("neural_loss"),
    "emotion_norm_in_rl": None if emo is None else float(emo.norm()),
    "snn_state_in_rl": rl.heavy_snn_state_vector is not None,
    "synapses_end": len(snn.synapses),
    "rl_current_episode": rl.current_episode,
    "wta_losers": snn.metrics.get("wta_losers"),
})
t0, fired0 = snn.current_time, stat["spikes_fired"]
import src.processes.snn_core_theus as core
dream_fired = [0]
core_fire = core._fire_impl
def dfire(ctx, sync=True):
    res = core_fire(ctx, sync=sync)
    dream_fired[0] += ctx.domain_ctx.snn_context.domain_ctx.metrics.get("fired_count", 0)
    return res
core._fire_impl = dfire
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    for step in range(10):
        agent.dream_step(step)
out.update({"dream_time_advance": snn.current_time - t0, "dream_spikes": dream_fired[0]})
print("RESULT " + json.dumps(out))
