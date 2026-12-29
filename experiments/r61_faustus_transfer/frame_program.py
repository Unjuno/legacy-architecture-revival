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


def executor(table,relations):
    """Bind a finite table to a standalone directed path executor."""
    if len(relations)!=4 or len(set(relations))!=4:
        raise ValueError('expected four distinct relation names')
    for template,label in table.items():
        if (template.count('{head}')!=1 or template.count('{tail}')!=1 or
                type(label) is not int or label not in range(4)):
            raise ValueError('invalid frame')
    classify = bind(table)

    def answer(story):
        facts = story['facts']
        labels = classify(facts)
        links = defaultdict(set)
        for f,y in zip(facts,labels,strict=True):
            if y>=0:
                links[f['head'],relations[y]].add(f['tail'])
        answers = []
        for q in story['queries']:
            active = {q['start']}
            for relation in q['relations']:
                active = {v for u in active for v in links.get((u,relation),())}
            answers.append(q['target'] in active)
        return labels,answers
    return answer
