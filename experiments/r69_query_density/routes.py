"""Frozen R69 serving routes; loading helpers keep marker workers framework-free."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
_TORCH_CONFIGURED=False
def load_table(path):
    return [(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(Path(path).read_text())]
def marker(edges, queries, rules):
    """Call the unchanged, hash-pinned R68 one-step executor."""
    sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
    from runtime import answer_queries
    triples=[(q['source'],int(q['relation']),q['target']) for q in queries]
    return answer_queries(edges,rules,triples)
def load_mlp(checkpoint, hidden=64):
    global _TORCH_CONFIGURED
    import torch
    sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
    from model import PathQueryMLP
    if not _TORCH_CONFIGURED:
        torch.set_num_interop_threads(1);torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
        _TORCH_CONFIGURED=True
    model=PathQueryMLP(hidden=hidden); model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True));model.eval()
    return model
def mlp_predict(row,model):
    import torch
    sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
    from path_features import row_features
    with torch.no_grad(): return [bool(float(v)>=0) for v in model(torch.from_numpy(row_features(row))).detach().cpu().tolist()]
