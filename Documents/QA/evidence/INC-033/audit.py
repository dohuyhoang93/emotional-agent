import sys, os, contextlib, io, json, collections
sys.path.insert(0, os.getcwd())
import numpy as np
from theus.engine import TheusEngine
# temporary in-memory patches for INC-032 and the discarded emotion vector
@contextlib.contextmanager
def edit(self):
    ver = self._core.state.version
    yield self._context
    self._core.compare_and_swap(ver, self._context.to_dict())
TheusEngine.edit = edit
import src.processes.snn_composite_theus as comp
oe = comp._encode_emotion_vector_impl
def enc(ctx):
    r = oe(ctx)
    for k,v in (r or {}).items(): setattr(ctx.domain_ctx, k, v)
pass  # emotion fix now comes from the patched source
st = collections.Counter()
os_ = comp._stdp_3factor_impl
def stdp(ctx):
    d = ctx.domain_ctx.snn_context.domain_ctx
    st["stdp_calls"] += 1
    if d.spike_queue.get(d.current_time): st["stdp_saw_spikes"] += 1
    if abs(float(getattr(ctx.domain_ctx, "td_error", 0) or 0)) > 1e-4: st["stdp_nonzero_dopamine"] += 1
    os_(ctx)
    t = d.heavy_tensors
    if "_fast_traces" in t: st["max_trace_x1000"] = max(st["max_trace_x1000"], int(1000*float(np.abs(t["_fast_traces"]).max(initial=0))))
comp._stdp_3factor_impl = stdp
of = comp._fire_impl
def fire(ctx, sync=True):
    r = of(ctx, sync=sync); st["spikes_fired"] += ctx.domain_ctx.snn_context.domain_ctx.metrics.get("fired_count",0); return r
comp._fire_impl = fire
import src.processes.agent_step_pipeline as pipe
od = pipe.process_neural_darwinism
def darwin(ctx):
    d = ctx.domain_ctx.snn_context.domain_ctx
    before = d.heavy_tensors.get("weights")
    before = None if before is None else before.copy()
    r = od(ctx)
    if r:
        st["darwin_runs"] += 1
        st["darwin_gc"] += r["metrics"]["darwinism_gc_count"]; st["darwin_new"] += r["metrics"]["darwinism_new_synapses"]
        if "weights" not in d.heavy_tensors: st["darwin_deleted_weight_matrix"] += 1
    return r
pipe.process_neural_darwinism = darwin
import run_experiments
from src.orchestrator.runtime_registry import get_runner
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config","experiments_sanity.json","--max-episodes","3","--headless"])
r = get_runner("Optimization_Sanity_Check"); a = r.coordinator.agents[0]; d = a.snn_ctx.domain_ctx
print("A. STDP:", dict(st))
print("B. spike_queue entries:", sum(len(v) for v in d.spike_queue.values()), "| vectorized flag:", d.heavy_tensors.get("use_vectorized_queue"))
from src.core.snn_context_theus import sync_to_heavy_tensors, ensure_heavy_tensors_initialized
ensure_heavy_tensors_initialized(a.snn_ctx); sync_to_heavy_tensors(a.snn_ctx)
W = d.heavy_tensors.get("weights")
if W is not None:
    obj = np.array([s.weight for s in d.synapses]); ten = np.array([W[s.pre_neuron_id,s.post_neuron_id] for s in d.synapses])
    print("C. synapses:", len(obj), "| object vs tensor weight differ:", int((np.abs(obj-ten)>1e-4).sum()), "| mean obj %.3f tensor %.3f"%(obj.mean(), ten.mean()))
cs = d.heavy_tensors.get("consecutive_correct"); cw = d.heavy_tensors.get("consecutive_wrong")
print("D. commitment: rl current_episode =", a.domain_ctx.current_episode, "| snn global current_episode =", a.snn_ctx.global_ctx.current_episode, "| max correct/wrong =", None if cs is None else (int(cs.max()), int(cw.max())))
print("E. wta:", {k:d.metrics.get(k) for k in ("wta_winners","wta_losers")})
# F. dream
from src.processes.snn_commitment_theus import COMMIT_STATE_SOLID
print("   weights moved from their initial range:", int(sum((x.weight<0.3)|(x.weight>0.7) for x in d.synapses)))
W0 = d.heavy_tensors["weights"].copy() if "weights" in d.heavy_tensors else None
t0 = d.current_time; st.clear()
import src.processes.snn_core_theus as core
of2 = core._fire_impl; fired=[0]
def fire2(ctx, sync=True):
    res = of2(ctx, sync=sync); fired[0]+=ctx.domain_ctx.snn_context.domain_ctx.metrics.get("fired_count",0); return res
core._fire_impl = fire2
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    for i in range(10): a.dream_step(i)
W1 = d.heavy_tensors.get("weights")
print("F. dream x10: time %d->%d | spikes fired %d | weights changed %s"%(t0, d.current_time, fired[0], None if W0 is None or W1 is None else int((np.abs(W0-W1)>1e-6).sum())))
# G. checkpoint round trip
from src.utils.snn_persistence import save_all_agents
from src.tools.brain_biopsy_theus import load_all_agents
import copy, tempfile
ck = tempfile.mkdtemp(dir=os.getcwd())
W = d.heavy_tensors.get("weights")
with contextlib.redirect_stdout(buf):
    save_all_agents([a.snn_ctx], ck, agents_rl_contexts=[a.rl_ctx])
saved = json.load(open(ck+"/agent_0_snn.json"))["synapses"]
if W is not None: print("G. checkpoint: saved weights differing from learned tensor:", sum(abs(s["weight"]-float(W[s["pre_neuron_id"],s["post_neuron_id"]]))>1e-4 for s in saved), "of", len(saved))
# H. social protocol
from src.processes.snn_social_learning_theus import process_social_learning_protocol
try:
    ret = process_social_learning_protocol(a.snn_ctx, [a.snn_ctx, a.snn_ctx], [(0,1.0),(1,0.0)])
    print("H. social returned:", str(ret)[:200], "| shadow synapses:", len(d.shadow_synapses))
except Exception as e: print("H. social error:", type(e).__name__, str(e)[:200])
