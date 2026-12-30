"""R852 variable-threshold descendants of the R851 executors."""


def bind(rules,thresholds,n):
    if len(thresholds)!=n or any(type(k)!=int or not 1<=k<=6 for k in thresholds):
        raise ValueError('one integer threshold in 1..6 per type')
    return {t:(a,b,thresholds[t[1]]) for t,(a,b) in rules.items()}


def fused(x,blob,queries,rules):
    out = 0
    for j,t in enumerate(queries):
        cross,rest,k = rules[t]
        for i in cross:
            if x[i] or blob[i]:
                out |= 1<<j
                break
        else:
            for i in rest:
                if x[i] or blob[i]:
                    k -= 1
                    if not k:
                        out |= 1<<j
                        break
    return out


def lanes(x,blob,queries,rules):
    bits = int.from_bytes(bytes(map(bool,x)),'little') | int.from_bytes(blob,'little')
    out = 0
    for j,t in enumerate(queries):
        cross,rest,k = rules[t]
        if bits & cross or (bits & rest).bit_count()>=k:
            out |= 1<<j
    return out
