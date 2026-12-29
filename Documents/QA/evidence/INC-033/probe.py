import sys, os, contextlib, io, json
sys.path.insert(0, os.getcwd())
patch = len(sys.argv) > 1 and sys.argv[1] == "patched"
from theus.engine import TheusEngine
if patch:
    @contextlib.contextmanager
    def edit(self):
        ver = self._core.state.version
        yield self._context
        self._core.compare_and_swap(ver, self._context.to_dict())
    TheusEngine.edit = edit
import run_experiments
from src.orchestrator.runtime_registry import get_runner
import src.processes.snn_composite_theus as comp
seen = {"calls": 0, "nonzero": 0}
orig = comp._encode_emotion_vector_impl
def spy(ctx):
    r = orig(ctx); seen["calls"] += 1
    if r and float(r["heavy_snn_emotion_vector"].norm()) > 0: seen["nonzero"] += 1
    return r
comp._encode_emotion_vector_impl = spy
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", "2", "--headless"])
r = get_runner("Optimization_Sanity_Check")
a = r.coordinator.agents[0]
d = a.domain_ctx
print("PATCHED" if patch else "STOCK")
print(" encoder calls/nonzero:", seen)
print(" emotion vec in RL ctx:", getattr(d, "heavy_snn_emotion_vector", None) is not None and float(d.heavy_snn_emotion_vector.norm()))
print(" snn state vec in RL ctx:", getattr(d, "heavy_snn_state_vector", None) is not None)
print(" episode_metrics:", a.episode_metrics)
print(" neural_loss:", d.metrics.get("neural_loss"), " td_error:", getattr(d, "td_error", None))
for l in open("results/Optimization_Sanity_Check/metrics.jsonl"):
    m = json.loads(l); print(" jsonl ep", m["episode"], {k: m["metrics"].get(k) for k in ("avg_reward","avg_wall_hit_count","neural_loss","neural_loss_avg")})
bad=[l for l in buf.getvalue().splitlines() if any(w in l for w in ("Traceback","Error","WARNING"))]
print(" error/warn lines:", len(bad), bad[:5])
