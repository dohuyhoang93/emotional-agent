import sys, os, contextlib, io, copy
sys.path.insert(0, os.getcwd())
import numpy as np
from theus.engine import TheusEngine
@contextlib.contextmanager
def edit(self):
    ver = self._core.state.version
    yield self._context
    self._core.compare_and_swap(ver, self._context.to_dict())
TheusEngine.edit = edit
mode = sys.argv[1]
import src.processes.snn_composite_theus as comp
o = comp._stdp_3factor_impl
def stdp(ctx):
    t = ctx.domain_ctx.snn_context.domain_ctx.heavy_tensors
    if mode == "clip" and "_fast_traces" in t:
        np.clip(t["_fast_traces"], 0, 0.5, out=t["_fast_traces"]); np.clip(t["_slow_traces"], 0, 0.5, out=t["_slow_traces"])
    o(ctx)
comp._stdp_3factor_impl = stdp
import run_experiments
from src.orchestrator.runtime_registry import get_runner
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config","experiments_sanity.json","--max-episodes","3","--headless"])
a = get_runner("Optimization_Sanity_Check").coordinator.agents[0]; d = a.snn_ctx.domain_ctx
print(mode, "| synapses left:", len(d.synapses), "| avg_reward:", round(a.episode_metrics["total_reward"],1))
if mode == "plain":
    from src.processes.snn_advanced_features_theus import _revolution_impl
    d.population_performance = [1.0]*200; a.snn_ctx.global_ctx.current_episode = 500
    other = copy.deepcopy(a.snn_ctx)
    for _ in range(3): _revolution_impl(a.snn_ctx, None, [a.snn_ctx, other])
    print("revolution: ancestor entries after 3 calls:", len(d.ancestor_weights))
    from src.processes.snn_social_learning_theus import process_social_learning_with_rankings
    before = len(other.domain_ctx.synapses)
    process_social_learning_with_rankings([a.snn_ctx, other], [(0,1.0),(1,0.0)], a.snn_ctx.global_ctx)
    pairs = [(s.pre_neuron_id, s.post_neuron_id) for s in other.domain_ctx.synapses]
    print("social: synapses", before, "->", len(pairs), "| duplicate pairs:", len(pairs)-len(set(pairs)))
