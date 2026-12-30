"""Replay a compiled frame bank without third-party packages or teacher weights."""
from pathlib import Path
import hashlib
import json
import sys
from r621 import data,frame,gen


def verify(root):
    support,cases = data()
    facts,gold = zip(*support)
    votes = json.loads((root/'support.json').read_text())['labels']
    for arm,name,labels in [('table','frames',votes),('gold_bank','author_frames',gold)]:
        record = json.loads((root/(arm+'.json')).read_text())
        raw = (root/(name+'.json')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==next(iter(record['files'].values()))
        bank = json.loads(raw)
        assert bank==frame.compile_bank(facts,labels)
        predict = frame.executor(bank,gen.REL)
        for row,(s,sid,mode,story,_) in zip(record['rows'],cases,strict=True):
            assert predict(story)==(row['labels'],row['answers'])
    assert all(name not in sys.modules for name in ['onnxruntime','sklearn','tokenizers','numpy'])
    print('Standalone table and author bank match all archived labels and answers')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
