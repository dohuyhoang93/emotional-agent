"""P02 r2: các trạng thái HỎNG mà AC của REQ r2 vẫn chấp nhận. Chạy với cwd là BẢN SAO repo.

Vá trong bộ nhớ, không sửa mã nguồn.
"""
import contextlib, io, os, sys, copy
sys.path.insert(0, os.getcwd())
import numpy as np, torch
from types import SimpleNamespace as NS
from src.core.snn_context_theus import (create_snn_context_theus, ensure_heavy_tensors_initialized,
                                        COMMIT_STATE_SOLID)
from src.processes.snn_learning_3factor_theus import _stdp_3factor_impl
from src.processes.snn_commitment_theus import _commitment_impl
from src.processes.snn_advanced_features_theus import process_assimilate_ancestor

def rl_wrap(snn, td=1.0, ep=1):
    return NS(domain_ctx=NS(snn_context=snn, td_error=td, current_episode=ep))

print("== A. AC-10 đạt trên object nhưng trọng số không đổi (kể cả khi F3 đã sửa)")
s = create_snn_context_theus(num_neurons=2, connectivity=1.1, seed=1)
d = s.domain_ctx; ensure_heavy_tensors_initialized(s)
d.current_time = 5; d.heavy_tensors['last_fire_times'][0] = 3
d.spike_queue = {5: [1]}        # giả lập F3 đã nối: STDP thấy xung sau
w0 = d.heavy_tensors['weights'][0, 1]
_stdp_3factor_impl(rl_wrap(s, td=1.0))
syn = [x for x in d.synapses if x.post_neuron_id == 1][0]
print(f"object trace_fast={syn.trace_fast}  tensor _fast_traces={d.heavy_tensors['_fast_traces']}  "
      f"delta_w={d.heavy_tensors['weights'][0,1]-w0:+.6f} (chỉ còn weight_decay)")

print("== B. SOLID không được bảo vệ trong STDP (tensor syn_commit_states không cập nhật)")
s = create_snn_context_theus(num_neurons=2, connectivity=1.1, seed=1)
d = s.domain_ctx; ensure_heavy_tensors_initialized(s)
s.global_ctx.commitment_threshold = 1
d.metrics['avg_reward'] = 1.0
for ep in (1, 2):
    _commitment_impl(rl_wrap(s, td=0.0, ep=ep))
print(f"commit_states matrix={d.heavy_tensors['commit_states'].tolist()}  "
      f"syn_commit_states (STDP dùng để giảm LR)={d.heavy_tensors['syn_commit_states'].tolist()}")

print("== C. assimilate chạy MỖI step: khi ancestor tồn tại, nhiễu lấn át tín hiệu học")
np.random.seed(0)
s = create_snn_context_theus(num_neurons=30, connectivity=0.15, seed=1)
d = s.domain_ctx
d.ancestor_weights = {x.synapse_id: x.weight for x in d.synapses}   # ancestor == trọng số hiện tại
w0 = np.array([x.weight for x in d.synapses])
fn = getattr(process_assimilate_ancestor, '__wrapped__', process_assimilate_ancestor)
for _ in range(300):
    fn(NS(domain_ctx=NS(snn_context=s)))
w1 = np.array([x.weight for x in d.synapses])
print(f"sau 300 step (1 episode): mean|dw|={np.abs(w1-w0).mean():.3f} corr(w0,w1)={np.corrcoef(w0,w1)[0,1]:.3f}")

print("== D. ancestor ghép theo synapse_id: cùng ID là cặp (pre,post) khác nhau giữa các agent")
a = create_snn_context_theus(num_neurons=100, connectivity=0.1, seed=42)
b = create_snn_context_theus(num_neurons=100, connectivity=0.1, seed=43)
pa = {x.synapse_id: (x.pre_neuron_id, x.post_neuron_id) for x in a.domain_ctx.synapses}
pb = {x.synapse_id: (x.pre_neuron_id, x.post_neuron_id) for x in b.domain_ctx.synapses}
common = set(pa) & set(pb)
print(f"ID chung={len(common)}  cùng (pre,post)={sum(pa[i]==pb[i] for i in common)}")

print("== E. AC-02 vẫn đạt khi mạng Q KHÔNG hề được cập nhật (bỏ optimizer.step)")
from theus.engine import TheusEngine
@contextlib.contextmanager
def edit(self):
    v = self._core.state.version
    yield self._context
    self._core.compare_and_swap(v, self._context.to_dict())
TheusEngine.edit = edit
torch.optim.Adam.step = lambda self, *a, **k: None
import src.coordination.multi_agent_coordinator as mac
init0 = {}
orig_init = mac.MultiAgentCoordinator.__init__
def init(self, *a, **k):
    orig_init(self, *a, **k)
    init0['w'] = copy.deepcopy(self.agents[0].domain_ctx.heavy_gated_network.state_dict())
mac.MultiAgentCoordinator.__init__ = init
import run_experiments
from src.orchestrator.runtime_registry import get_runner
buf = io.StringIO()
def run(n):
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        run_experiments.main(["--config", "experiments_sanity.json", "--max-episodes", str(n), "--headless"])
    return get_runner("Optimization_Sanity_Check").coordinator.agents[0]
ag = run(2)
m = ag.domain_ctx.metrics
changed = any(not torch.equal(init0['w'][k], v) for k, v in ag.domain_ctx.heavy_gated_network.state_dict().items())
print(f"reward ep cuối={ag.episode_metrics['total_reward']:.2f} neural_loss={m.get('neural_loss')} "
      f"avg_q_predicted={m.get('avg_q_predicted')} network_changed={changed}")

print("== F. Học lỗi giữa chừng: pipeline vẫn chạy, AC-02 vẫn đạt (AC-07 chỉ nói lỗi sync)")
import src.processes.rl_processes as rp
real = rp.update_q_learning
calls = {"n": 0}
def flaky(ctx):
    calls["n"] += 1
    if calls["n"] % 10 != 1: raise RuntimeError("learning broken")
    return real(ctx)
rp.update_q_learning = flaky
ag = run(2)
m = ag.domain_ctx.metrics
print(f"update_q_learning gọi={calls['n']} (90% lần gọi bị lỗi); steps={ag.episode_metrics['steps']} "
      f"reward ep cuối={ag.episode_metrics['total_reward']:.2f} (≠0) neural_loss={m.get('neural_loss')}; "
      f"dòng 'Error in Parallel Learning'={buf.getvalue().count('Error in Parallel Learning')}")
