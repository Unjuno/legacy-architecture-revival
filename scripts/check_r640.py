"""Check every deployed output and apply separate quality, speed and resource gates."""
from pathlib import Path
import random
import sys
import numpy as np
from scipy.stats import t
from check_r638 import read,publish,contrast


def audit(targets,models,root):
    info = read(targets/'targets.json')
    data = read(models/'models.json')
    index = np.array(info['truth'])
    return check(info,data,root,('fusion','mixed','sparse'))


def check(info,data,root,arms):
    index = np.array(info['truth'])
    report,latency = {},{}
    for arm in arms:
        rss,load,size,times,warm = [],[],[],[],[]
        expected = [np.flatnonzero(v).tolist() for v in data[arm]['pred']]
        for i in range(3):
            r = read(root/f'{arm}-{i}.json')
            assert r['arm']==arm and r['seed']==64001+i
            order = list(range(24))
            random.Random(r['seed']).shuffle(order)
            assert [v['i'] for v in r['rows']]==order
            rows = sorted(r['rows'],key=lambda v:v['i'])
            assert [v for row in rows for v in row['indices']]==expected
            times.append([row['ns'] for row in rows])
            size.append(r['size'])
            rss.append(r['rss'])
            load.append(r['load'])
            warm.append(r['warm'])
        assert len(set(size))==1
        latency[arm] = np.median(times,axis=0)
        report[arm] = dict(rss_kib=rss,bytes=size[0],load_ms=np.median(load)/1e6,
                           warm_ms=np.median(warm)/1e6,ms=np.percentile(np.array(times)/1e6,[0,50,100]).tolist(),
                           rows_per_s=32e9/np.mean(times))
        if arm=='fusion':
            continue
        q = contrast(index,np.array(data[arm]['pred']),np.array(data['fusion']['pred']),info['groups'])
        speed = latency['fusion']/latency[arm]
        radius = t.ppf(.975,23)*speed.std(ddof=1)/np.sqrt(24)
        lo,hi = speed.mean()-radius,speed.mean()+radius
        resource_ok = max(rss)<=max(report['fusion']['rss_kib']) and size[0]<=report['fusion']['bytes']
        gate = 'FAIL' if not resource_ok or q['status']=='FAIL' or hi<2 else (
               'PASS' if q['status']=='PASS' and lo>=2 else 'UNCERTAIN')
        report[arm].update(gate=gate,quality=q,speed=[lo,speed.mean(),hi])
    return report


if __name__=='__main__':
    paths = list(map(Path,sys.argv[1:]))
    publish(paths[-1]/'report.json',audit(*paths))
