"""Run python Source/verify.py /path/to/complete/Buildica. Run Check-F.py and Motion/check.py as documented too."""
from layout import *
import sys,itertools,collections
import cadquery as cq,numpy as np
source=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'design'
s=source/'Print/STEP/Parts'
def load(path):return cq.importers.importStep(str(path)).val()
def cad(p):return load(next(s.glob(p+'-*.step')))
tier=load(root/'CAD/Tier.step')
sizes=json.load(open(root/'Checks/dims.json'))
bins={k:cad(k).translate(v) for k,v in origin.items()}
pack=[];count=collections.Counter();printcount=collections.Counter('ABCDEF')
for i,(zone,p,x,y,z,w,d,h,r,_) in enumerate(items):
 a=cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
 bb=a.BoundingBox()
 if zone in bins:
  assert z+h<=41.5
  assert a.intersect(bins[zone]).Volume()<1e-5,(zone,p)
  # The entire vertical loading path must clear posts and wall features.
  swept=cq.Solid.makeBox(w,d,44-z,(x-w/2,y-d/2,z))
  assert swept.intersect(bins[zone]).Volume()<1e-5,(zone,p,'drop')
 else:
  assert z+h<=69
  assert a.intersect(tier).Volume()<1e-5,(zone,p)
  assert 2.8<=abs(x)-w/2 and abs(x)+w/2<=145.4
  assert 1<=abs(y)-d/2 and abs(y)+d/2<=107.3
 if p in sizes and p!='P27':
  dims=np.diff(sizes[p],axis=0).ravel()
  if r=='90':dims=dims[[1,0,2]]
  assert np.all(dims<=[w+1.e-4,d+1.e-4,h+1.e-4]),(p,dims,w,d,h)
  count[p]+=1
 elif p=='P27':
  assert 9*6.1+5.8<w and 33+34<d and 5.8<h
  count[p]=20
 elif p=='Jumpers':
  assert 122.19<=w and 103<=d and 22.1<=h
  count.update(dict(P17a=40,P17b=40,P17c=40))
 elif p=='Links':
  assert 27+10+2<w and 10<d and 4*2<h
  printcount.update(dict(L=4,W=4))
 else:
  printcount[p]+=1;b=cad(p).BoundingBox()
  assert np.allclose(sorted([w,d,h]),sorted([b.xlen,b.ylen,b.zlen]),atol=.002),p
 for name,b in pack:assert a.intersect(b).Volume()<1.e-5,(p,name)
 pack.append((p,a))
print('A and B checked against STEP including vertical access. Both loaded upper halves checked against Tier.step. Non-overlapping locations',len(pack))
print('Max packed Z in A/B',max(x.BoundingBox().zmax for n,x in pack if x.BoundingBox().zmin<43),'vs 43. Upper',max(x.BoundingBox().zmax for n,x in pack),'vs 71.')
for k,p in [('C','P'),('E','S')]:
 b=cad(p).translate(origin[k]).translate((0,0,36))
 assert b.intersect(bins[k]).Volume()<1e-5 and b.distance(tier)>1.99
 assert b.BoundingBox().zmin>=39-1e-4
 printcount[p]+=1
print('P and S seat on C and E, Z39 to 41. Maximum C and E packet elevations 37.2 and 38, checked separately.')
count.update(dict(P03=4,P04=2,P37=2,P26=2,P05=2,P24=1))
with open(root/'Checks/F/F-positions.csv',encoding='utf-8-sig') as f:
 rows=list(csv.DictReader(f));c=collections.Counter(row['Model'] for row in rows)
print('F envelope breakdown',dict(c))
assert c.pop('P23-resistor')==2 and c.pop('P23-disc')==2 and c['P23']==1
c['P38b']=12
count.update(c)
manifest=list(csv.DictReader(open(root/'Checks/Manifest.csv',encoding='utf-8-sig')))
target={r['Model file']:int(r['Qty per kit']) for r in manifest}
zones={row[1]:row[0] for row in items}
zones.update({k:'F' for k in c})
zones.update(P03='E + D (horns)',P04='C',P37='C',P26='C',P05='D',P24='E',P17a='UL back',P17b='UL back',P17c='UL back')
assert count==target, (count-collections.Counter(target),collections.Counter(target)-count)
with (root/'Pack-list.csv').open('w',encoding='utf-8-sig') as f:
 t=csv.writer(f);t.writerow(['Location','Model','Order ID','Contents','Unit','Required','Allocated'])
 for r in sorted(manifest,key=lambda x:(zones[x['Model file']],x['Model file'])):
  k=r['Model file'];t.writerow([zones[k],k,r['Order ID'],r['Component'],r['Unit'],target[k],count[k]])
print('Manifest rows allocated',len(count),'of',len(target),'P17 wires',sum(count[k] for k in count if k.startswith('P17')))
prods={row['STL name'][0]:int(row['Quantity']) for row in csv.DictReader(open(source/'Print/Plate-parts.csv',encoding='utf-8-sig')) if row['X2D geometry plate'][0]=='0'}
assert prods==printcount
print('Printed production parts checked for allocation',sum(printcount.values()),'in',len(prods),'designs',dict(printcount))
print('PASS for the assumed sizes. This is a study of storage volumes using the accompanying motion, small-parts and wire checks. No physical packing test.')
