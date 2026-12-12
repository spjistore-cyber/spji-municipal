"""Reproducible coverage measurements, no personal addresses in logs."""
import json, random, sys
from auto_calibration import norm
from collections import defaultdict

def audit(payload):
    rows = payload['addresses']
    expected = ['34 avenue Gambetta','3 bis rue Louis Blanc','112 Bd Paul Vaillant Couturier',
                '27 rue Greta Garbo','3 rue Lazare Carnot','35 rue Eugénie','7 rue de Varennes',
                '42 avenue Diderot','10 rue Charles Delescluze','23 rue Eugène Gathé',
                '10 rue des Fauvettes','18 rue Paul Painlevé']
    index = {norm(r[0]):r for r in rows}
    checks = [index[norm(s)][1:3] for s in expected]
    assert checks[:2]==[[1,6],[1,6]]
    buckets=defaultdict(list)
    for r in rows:
        buckets[round(r[4]*200),round(r[5]*200)].append(r)
    rng=random.Random(95280)
    for bucket in buckets.values():
        rng.shuffle(bucket)
    sample=[]
    while len(sample)<100:
        for bucket in rng.sample(list(buckets.values()),len(buckets)):
            if bucket: sample.append(bucket.pop())
    print('12 cas, ordre du cahier des charges',checks)
    for group in [sample[:10],sample[:30],sample[:100],rows]:
        print(len(group), 'OM, tri, deux',*[sum(all(r[i]>=0 for i in cols) for r in group)
                                           for cols in [(1,),(2,),(1,2)]])
if __name__=='__main__':
    audit(json.load(open(sys.argv[1])))
