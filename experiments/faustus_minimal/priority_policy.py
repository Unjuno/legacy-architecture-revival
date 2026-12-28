"""Execute a checked R475/476 policy with an integer comparison callback."""
from itertools import permutations, product

ORDERS = tuple(product(permutations(range(3)),product((-1,1),repeat=3)))


def compile_policy(data, *, depth=9):
    if depth not in (9,10):
        raise ValueError("unsupported depth")
    size = 1 << depth
    queries = data['queries']
    actions = data['actions']
    keys = ['']+[format(i,'b')[1:] for i in range(2,size)]
    if set(queries)!=set(keys) or len(actions)!=size:
        raise ValueError('incomplete policy')
    packed = bytearray()
    for k in keys:
        s = queries[k]
        if len(s)!=3 or not any(s) or any(type(x)!=int or abs(x)>1 for x in s):
            raise ValueError('invalid probe')
        packed.append(13+9*s[0]+3*s[1]+s[2])
    for a in actions:
        if type(a)!=int or not -1<=a<48:
            raise ValueError('invalid order')
        packed.append(a+1)
    return bytes(packed)


def acquire(policy,ask, *, depth=9):
    """Use compile_policy output. Return (permutation, signs) or None."""
    if depth not in (9,10) or type(policy)!=bytes or len(policy)!=(2 << depth)-1:
        raise ValueError('invalid payload')
    i = 0
    for _ in range(depth):
        v = policy[i]
        if v>26 or v==13:
            raise ValueError('invalid probe')
        y = ask((v//9-1,v//3%3-1,v%3-1))
        if type(y)!=int or y not in (0,2):
            return None
        i = 2*i+1+y//2
    y = ask((0,0,0))
    a = policy[i]
    if a>48:
        raise ValueError('invalid order')
    return ORDERS[a-1] if a and type(y)==int and y==1 else None


def acquire_balanced(policy,ask,rng, *, depth=9):
    """Draw one coordinate frame per call. Answers must be frame-independent."""
    axes,signs = rng.choice(ORDERS)
    a,b,c = axes
    u,v,w = signs

    def translate(x):
        y = [0,0,0]
        y[a],y[b],y[c] = u*x[0],v*x[1],w*x[2]
        return ask(tuple(y))

    order = acquire(policy,translate,depth=depth)
    if order is None:
        return None
    p,d = order
    return tuple(axes[i] for i in p),tuple(signs[i]*s for i,s in zip(p,d))
