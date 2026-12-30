"""Cross source retention with index layout in isolated child processes."""
from r833 import Path,sys,json,os,subprocess,child,levels,checkpoints,fixture

arms = ('list','hybrid')
conditions = tuple((m,keep) for keep in (False,True) for m in arms)


def mixed(seed,i,names):
    return fixture(seed,i,names,level=levels[(seed+i)%3])


def measure(root):
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(83401,83417):
            j = seed%4
            for m,keep in conditions[j:]+conditions[:j]:
                args = [sys.executable,__file__,'child',str(seed),m,str(int(keep))]
                output = subprocess.check_output(args,env=dict(os.environ,PYTHONHASHSEED='0'),text=True)
                print(output.strip(),file=f,flush=True)


if __name__=='__main__':
    if sys.argv[1]=='child':
        keep = bool(int(sys.argv[4]))
        row = child(int(sys.argv[2]),sys.argv[3],arms=arms,fixture=mixed,
                    checkpoints=checkpoints,retain=keep)
        print(json.dumps(dict(retain=keep,**row)))
    else:
        measure(Path(sys.argv[1]))
