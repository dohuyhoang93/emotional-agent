import sys, os; sys.path.insert(0, os.getcwd())
from src.core.snn_context_theus import create_snn_context_theus
from src.processes.snn_advanced_features_theus import _revolution_impl
from src.processes.snn_social_learning_theus import process_social_learning_with_rankings
a, b = create_snn_context_theus(num_neurons=100, connectivity=0.1), create_snn_context_theus(num_neurons=100, connectivity=0.1)
a.domain_ctx.population_performance = [float(i) for i in range(200)]
for ep in (500, 700, 900):
    a.global_ctx.current_episode = ep
    r = _revolution_impl(a, None, [a, b])
    print("revolution ep", ep, "| returned keys:", list(r or {}), "| ancestor entries stored:", len(a.domain_ctx.ancestor_weights), "| triggered:", a.domain_ctx.revolution_triggered)
for i in range(3):
    process_social_learning_with_rankings([a, b], [(0,1.0),(1,0.0)], a.global_ctx)
    pairs = [(s.pre_neuron_id, s.post_neuron_id) for s in b.domain_ctx.synapses]
    print("social round", i+1, "| learner synapses:", len(pairs), "| duplicate pairs:", len(pairs)-len(set(pairs)))
