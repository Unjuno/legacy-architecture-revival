"""R841 Boolean grammar. Trusted dense 0/1 bytes, little endian."""


def compile_lanes(rules):
    def mask(indices):
        return sum(1 << (8*i) for i in indices)
    return {t:(mask(cross),mask(rest)) for t,(cross,rest) in rules.items()}


def encode(visible):
    """Unknown positions contribute zero. Hidden BLOB is zero elsewhere."""
    return int.from_bytes(bytes(map(bool,visible)), 'little')


def evaluate(bits,queries,rules):
    out = 0
    for j,t in enumerate(queries):
        cross,rest = rules[t]
        if bits & cross or (bits & rest).bit_count()>=2:
            out |= 1<<j
    return out


def short_loop(x,queries,rules):
    out = 0
    for j,t in enumerate(queries):
        cross,rest = rules[t]
        for i in cross:
            if x[i]:
                out |= 1<<j
                break
        else:
            count = 0
            for i in rest:
                count += x[i]
                if count>=2:
                    out |= 1<<j
                    break
    return out


def fused(x,blob,queries,rules):
    """Hidden BLOB has zero at every visible position."""
    out = 0
    for j,t in enumerate(queries):
        cross,rest = rules[t]
        for i in cross:
            if x[i] or blob[i]:
                out |= 1<<j
                break
        else:
            count = 0
            for i in rest:
                if x[i] or blob[i]:
                    count += 1
                    if count==2:
                        out |= 1<<j
                        break
    return out
