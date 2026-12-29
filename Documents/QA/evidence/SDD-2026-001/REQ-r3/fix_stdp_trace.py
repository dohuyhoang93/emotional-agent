"""Thử nghiệm (chạy trên BẢN SAO đã áp candidate-emotional-agent.patch): cộng trace vào đúng tensor."""
p = "src/processes/snn_learning_3factor_theus.py"
s = open(p, newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
s = s.replace("\r\n", "\n")
old = "                syn.last_active_time = domain.current_time\n"
new = old + """                i = t['_syn_index'][id(syn)]
                t['_fast_traces'][i] += 1.0
                t['_slow_traces'][i] += 1.0
"""
assert s.count(old) == 1
s = s.replace(old, new)
old = "    # Step 1: Vectorized trace decay"
assert s.count(old) == 1
s = s.replace(old, "    if '_syn_index' not in t or len(t['_syn_index']) != len(domain.synapses) or any(id(x) not in t['_syn_index'] for x in domain.synapses[-1:]):\n        t['_syn_index'] = {id(x): i for i, x in enumerate(domain.synapses)}\n\n" + old)
open(p, "w", newline="").write(s.replace("\n", nl))
