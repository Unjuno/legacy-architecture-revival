"""Compile entailed bits without assuming monotone model predictions."""


def consequences(row,budget=0):
    valid = [k for k in range(1,7) if sum(
        (d>=k)!=(b>0) for d,b in enumerate(row,1) if b)<=budget]
    if not valid:
        return [None]*5
    return [False if d<min(valid) else True if d>=max(valid) else None
            for d in range(1,6)]


def compile_repair(table):
    keys,local,context = table
    patched = local.copy()
    for row,i in keys.items():
        for j,v in enumerate(consequences(row)):
            if v is not None:
                patched[i,j] = float('inf') if v else -float('inf')
    return keys,patched,context
