"""Finite role-normalized relation lookup. Runtime needs only the standard library."""
from collections import Counter, defaultdict


def key(fact):
    return fact['text'].replace(fact['head'],'{head}').replace(fact['tail'],'{tail}')


def compile_bank(facts,labels):
    votes = defaultdict(Counter)
    for f,y in zip(facts,labels,strict=True):
        if type(y) is not int or y not in range(4):
            raise ValueError('invalid relation')
        votes[key(f)][y] += 1
    return {k:min(c,key=lambda y:(-c[y],y)) for k,c in votes.items()}


def grams(text):
    return {text[i:i+3] for i in range(len(text)-2)}


def bind(table,nearest=False):
    refs = {k:grams(k) for k in sorted(table)} if nearest else {}

    def classify(fact):
        k = key(fact)
        if k in table:
            return table[k]
        if not nearest:
            return -1
        bag = grams(k)
        winner = max(refs,key=lambda r:len(bag&refs[r])/len(bag|refs[r]))
        return table[winner]
    return lambda facts:[classify(f) for f in facts]
