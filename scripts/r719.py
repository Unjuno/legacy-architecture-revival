"""Retain within-task candidate agreement before pooling."""
from r707 import SELF, OTHER
import json
from r715 import (build,now,np,train,execute,hist,panels,TEST,noisy,Path,save,sys)


def encoders():
    start = now()
    index,table = build()
    mid = now()
    offsets = {bag:2*(4*(len(set(bag))-1)+sum(bag.count(i)>1 for i in set(bag)))
               for bag in index}
    setup = [mid-start,now()-mid]

    def encode(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    def joint(rows):
        ids = [offsets[bag]+y for row in rows for bag,y in row]
        return np.concatenate((hist(rows),np.bincount(ids,minlength=40)))

    start = now()
    match = table[:,:,0]+table[:,:,3]
    setup.append(now()-start)

    def augmented(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        counts = match[ids].reshape(len(rows),8,15).sum(1,dtype=np.uint8)
        bins = 9*counts[:,SELF].max(1)+counts[:,OTHER].max(1)
        return np.concatenate((joint(rows),np.bincount(bins,minlength=81)))

    return index, offsets, match, setup, encode, joint, augmented


def run(seed):
    old = json.loads(Path(f'results/r717/{seed+200}.json').read_text())
    base = [np.array(a) for a in old['model']]
    _,_,_,setup,encode,joint,augmented = encoders()
    model,cost = train(seed,encode,augmented)
    arms = [(None,0,hist),(base,1,joint),(model,1,augmented)]
    data = []
    for i,(batch,rates,bags) in enumerate(panels(seed+400,TEST)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        out = [None]*3
        times = [[],[],[]]
        for j in range(3):
            for r in range(3):
                m = (i+j+r)%3
                start = now()
                pred,mid = execute(obs,orders,bags,encode,*arms[m])
                end = now()
                assert out[m] in (None,pred)
                out[m] = pred
                times[m].append([mid-start,end-mid])
        data.append([out,times])
    return dict(data=data,setup=setup,offline=cost,model=[w.tolist() for w in model])


if __name__=='__main__':
    for seed in range(71501,71506):
        save(Path(sys.argv[1])/f'{seed+400}.json',run(seed))
