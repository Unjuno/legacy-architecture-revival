#!/usr/bin/env python3
"""Read-only mechanism diagnostic for archived R21b counters and component times."""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results/faustus_r21b_search_comparison_20261205_r1/metrics.json"
OUT = ROOT / "results/faustus_r21b_crossover_diagnostic_20261207_r1/diagnostic.json"

data = json.loads(SRC.read_text())
groups = []
for degree in sorted({r["degree"] for r in data}):
    rows = [r for r in data if r["degree"] == degree]
    m_ns = [statistics.median(r["M_reps_ns"]) for r in rows]
    q_ns = [statistics.median(r["Q_reps_ns"]) for r in rows]
    entry = {"degree": degree, "graphs": len(rows),
             "mean_q_over_m": statistics.mean(q/m for q, m in zip(q_ns, m_ns)),
             "mean_per_graph_m_ms": statistics.mean(m_ns)/1e6,
             "mean_per_graph_q_ms": statistics.mean(q_ns)/1e6,
             "mean_m_state_expansions": statistics.mean(r["M_stats"]["state_expansions"] for r in rows),
             "mean_q_state_expansions": statistics.mean(r["Q_stats"]["state_expansions"] for r in rows),
             "mean_m_edge_attempts": statistics.mean(r["M_stats"]["edge_transition_attempts"] for r in rows),
             "mean_q_edge_attempts": statistics.mean(r["Q_stats"]["edge_transition_attempts"] for r in rows),
             "mean_m_components_ms": [statistics.mean(r["M_components_ns"][i] for r in rows)/1e6 for i in range(3)],
             "mean_q_components_ms": [statistics.mean(r["Q_components_ns"][i] for r in rows)/1e6 for i in range(3)]}
    groups.append(entry)
result = {"source": str(SRC.relative_to(ROOT)), "graphs": len(data),
          "interpretation": "Descriptive post-hoc mechanism diagnostic of saved counters and component timings; no timing rerun, inferential test, or causal attribution.",
          "component_order": ["graph/adjacency build", "path recognition", "record grouping and descriptor construction"],
          "groups_by_degree": groups}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
print(json.dumps(result, indent=2, sort_keys=True))
