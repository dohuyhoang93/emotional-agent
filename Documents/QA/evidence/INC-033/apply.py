import sys
def sub(f, old, new):
    s = open(f, newline="").read()
    if "\r\n" in s:
        old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
    assert s.count(old) == 1, (f, old, s.count(old))
    open(f, "w", newline="").write(s.replace(old, new))
# F2: apply the encoder output that is currently discarded
sub("src/processes/snn_composite_theus.py", "    _encode_emotion_vector_impl(ctx)\n",
    "    for key, value in (_encode_emotion_vector_impl(ctx) or {}).items():\n        setattr(ctx.domain_ctx, key, value)\n")
# F3: STDP must read the neurons that fired this tick (spike_queue is never filled)
sub("src/processes/snn_learning_3factor_theus.py",
    "    current_spikes = set(domain.spike_queue.get(domain.current_time, []))\n",
    "    ensure_heavy_tensors_initialized(snn_ctx)\n    fired = np.flatnonzero(domain.heavy_tensors['last_fire_times'] == domain.current_time)\n    current_spikes = set(fired.tolist())\n")
# F4: learned weights must reach the synapse objects (source of truth for save/rebuild/social)
sub("src/core/snn_context_theus.py",
    "         N = len(domain.neurons)\n         \n         for synapse in domain.synapses:",
    "         N = len(domain.neurons)\n         weights = domain.heavy_tensors.get('weights')\n         \n         for synapse in domain.synapses:")
sub("src/core/snn_context_theus.py",
    "                 if traces is not None:\n",
    "                 if weights is not None:\n                     synapse.weight = float(weights[u, v])\n                 if traces is not None:\n")
# F5: the commitment layer needs the episode number
sub("src/orchestrator/processes/p_advance_episode.py",
    "                    agent.snn_ctx.global_ctx.current_episode = new_sig_counter\n",
    "                    agent.snn_ctx.global_ctx.current_episode = new_sig_counter\n                    agent.domain_ctx.current_episode = new_sig_counter\n")
# F6: dreaming must reach the tensors, advance time, and use the dream reward as dopamine
f = "src/agents/rl_agent.py"
sub(f, "        ctx = self.rl_ctx\n        try:\n            process_inject_dream_stimulus(ctx)\n",
       "        from src.processes.snn_core_theus import _tick_impl\n        from src.core.snn_context_theus import sync_to_heavy_tensors, sync_from_heavy_tensors\n\n        ctx = self.rl_ctx\n        awake_td_error = ctx.domain_ctx.td_error\n        try:\n            process_inject_dream_stimulus(ctx)\n            sync_to_heavy_tensors(ctx.domain_ctx.snn_context)\n")
sub(f, "            apply_dream_reward(ctx)\n            process_stdp_3factor(ctx)\n            process_decode_dream(ctx)\n",
       "            reward = apply_dream_reward(ctx)\n            ctx.domain_ctx.td_error = reward['domain_ctx.intrinsic_reward']\n            process_stdp_3factor(ctx)\n            process_decode_dream(ctx)\n            sync_from_heavy_tensors(ctx.domain_ctx.snn_context)\n            _tick_impl(ctx)\n")
sub(f, "            logging.getLogger(\"Theus\").warning(f\"Dream step {time_step} failed: {e}\")\n",
       "            logging.getLogger(\"Theus\").warning(f\"Dream step {time_step} failed: {e}\")\n        finally:\n            ctx.domain_ctx.td_error = awake_td_error\n")
