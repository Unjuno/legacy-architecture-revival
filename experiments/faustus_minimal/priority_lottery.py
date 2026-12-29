"""Compile R495-style lotteries. Runtime accepts trusted compiler output."""
from struct import pack, unpack_from
from .priority_policy import ORDERS, compile_policy

UNITS = 10**7


def compile_lottery(mix, *, full=False):
    if not 1 <= len(mix) <= 255:
        raise ValueError("invalid tree count")
    tables = []
    for _, weights, tree in mix:
        if len(weights)!=64 or any(type(w)!=int or not 0<=w<=UNITS for w in weights):
            raise ValueError("invalid lottery mass")
        table = compile_policy(tree,depth=10)
        if tables and tables[0][:63]!=table[:63]:
            raise ValueError("prefix disagreement")
        tables.append(table)
    records = bytearray()
    offsets = []
    for p in range(64):
        offsets.append(len(records))
        total = 0
        for j,(_,weights,_) in enumerate(mix):
            if not weights[p]:
                continue
            total += weights[p]
            if total>UNITS:
                raise ValueError("excess lottery mass")
            records.extend(pack('<I',total))
            if full:
                records.append(j)
            else:
                for level in range(5):
                    start = ((64+p)<<level)-1
                    records.extend(tables[j][start:start+(1<<level)])
    offsets.append(len(records))
    if len(records)>65535:
        raise ValueError("record area too large")
    return (bytes([int(full)])+tables[0][:63]+pack('<65H',*offsets)+records+
            (b''.join(tables) if full else b''))


def acquire_lottery(blob,ask,rng):
    full = blob[0]
    i = 0
    for _ in range(6):
        v = blob[1+i]
        y = ask((v//9-1,v//3%3-1,v%3-1))
        if type(y)!=int or y not in (0,2):
            return None
        i = 2*i+1+y//2
    start,end = unpack_from('<HH',blob,64+2*(i-63))
    ticket = rng.randrange(UNITS)
    for pos in range(194+start,194+end,5 if full else 35):
        if ticket<unpack_from('<I',blob,pos)[0]:
            if full:
                base = 194+unpack_from('<H',blob,192)[0]+2047*blob[pos+4]
            else:
                base = pos+4
                i = 0
            break
    else:
        # Match the fixed external query budget even on a hold.
        for _ in range(4):
            ask((-1,0,0))
        ask((0,0,0))
        return None
    for _ in range(4):
        v = blob[base+i]
        y = ask((v//9-1,v//3%3-1,v%3-1))
        if type(y)!=int or y not in (0,2):
            return None
        i = 2*i+1+y//2
    y = ask((0,0,0))
    a = blob[base+i]
    return ORDERS[a-1] if a and type(y)==int and y==1 else None
