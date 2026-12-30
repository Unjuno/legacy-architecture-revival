"""Independent realized benefit replication, preserving zero-hit tasks."""
from r860 import Path,sys,json,subprocess,setup,clock,inputs,detect


def run(root):
    priors,base = setup()
    (root/'meta.json').write_text(json.dumps(dict(revision=subprocess.getoutput('git rev-parse HEAD'))))
    with (root/'runs.jsonl').open('x') as dest:
        for seed in range(86301,86813):
            for f in range(2):
                for i,(ks,z,x,q) in enumerate(inputs(seed,f)):
                    start = clock()
                    mask,answers = detect(z,x,q,priors,base,True)
                    row = dict(seed=seed,f=f,i=i,mask=mask,answers=answers,ns=clock()-start)
                    print(json.dumps(row),file=dest)


if __name__=='__main__':
    run(Path(sys.argv[1]))
