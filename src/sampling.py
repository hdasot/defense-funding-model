"""Stratified draws. Keep keys and evaluation frames away from reviewers."""
import random
from collections import defaultdict


def draw(frame, n, seed):
    rng=random.Random(seed)
    groups=defaultdict(list)
    for x in frame:
        groups[x['stratum']].append(x)
    if n < len(groups):
        raise ValueError('Too few draws')
    quota={k:1 for k in groups}
    for _ in range(min(n,len(frame))-len(groups)):
        k=max(groups,key=lambda k:len(groups[k])/(quota[k]+1) if quota[k]<len(groups[k]) else -1)
        quota[k]+=1
    sample=[]
    for k,items in groups.items():
        prob=quota[k]/len(items)
        for x in rng.sample(items,quota[k]):
            sample.append(dict(**x,probability=prob,weight=1/prob,population=len(items)))
    rng.shuffle(sample)
    return sample


def blind(item, rows, code):
    result=dict(case=code, decision='', sources='', notes='')
    for side in ('i','j'):
        if side in item:
            r=rows[item[side]]
            for field in ('Company','Award Title','Contract','Agency Tracking Number','Award Year','Branch','Topic Code','Proposal Award Date'):
                result[side+' '+field]=str(r[field] or '')
    return result
