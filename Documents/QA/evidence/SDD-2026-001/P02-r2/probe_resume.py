"""P02 r2: checkpoint/resume khôi phục gì. Chạy với cwd là BẢN SAO repo."""
import contextlib, io, os, sys, json, glob, inspect
sys.path.insert(0, os.getcwd())
import numpy as np, torch
from src.core.snn_context_theus import create_snn_context_theus
from src.utils.snn_persistence import save_snn_agent
from src.tools.brain_biopsy_theus import load_all_agents
import tempfile
a = create_snn_context_theus(num_neurons=10, connectivity=0.3, seed=1)
a.domain_ctx.current_time = 1234
a.domain_ctx.ancestor_weights = {0: 0.5}
d = tempfile.mkdtemp()
save_snn_agent(a, None, 0, d)
saved = json.load(open(f"{d}/agent_0_snn.json"))
b = create_snn_context_theus(num_neurons=10, connectivity=0.3, seed=1)
load_all_agents(d, [b])
print("saved keys:", sorted(saved), "| metadata:", sorted(saved["metadata"]))
print(f"current_time saved=1234 loaded={b.domain_ctx.current_time}; ancestor loaded={b.domain_ctx.ancestor_weights}")
print("optimizer/RNG/episode/config hash trong checkpoint:",
      [k for k in ("optimizer", "rng", "episode", "config_hash") if k in json.dumps(sorted(saved) + sorted(saved['metadata']))])
