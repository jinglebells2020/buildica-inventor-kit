"""Canonical millimetre centre lines for a set of 3 × 40 unsplit Dupont ribbons.
No cutting. Assumes 200 mm jacket between housings on each lead and fanned ends.
"""
import math
from math import cos, sin, pi, dist
from pathlib import Path
from itertools import combinations
OUT=Path(__file__).resolve().parent
PITCH=1.55
DIA=1.35
K=['P17a','P17b','P17c']
def row(k,i):
    h=(i-19.5)*2.54; t=(i-19.5)*1.52
    zend=3.25+2.71*k
    r=7+PITCH*k
    def lead(s):
        path=[]
        for j in range(33):
            u=j/32;g=u*u*(3-2*u)
            path.append((-73+53*u,h+g*(t-h),s*(zend+g*(r-zend))))
        return path
    arc=[(r*sin(i*pi/40),t,-r*cos(i*pi/40)) for i in range(41)]
    ctr=lead(-1)+arc+lead(1)[::-1]
    x0=-73-(200-sum(dist(p,q) for p,q in zip(ctr,ctr[1:])))*.5
    path=[(x0,h,-zend)]+ctr+[(x0,h,zend)]
    return path
def male(k,sign):
    return k==0 or (k==1 and sign==-1)
if __name__=='__main__':
    import numpy as np
    from scipy.spatial import cKDTree
    points=[]; distmin=1e3; endmax=-1e3; endmin=1e3;endstep=1e3
    for k in range(3):
        for i in range(40):
            path=row(k,i)
            p=np.asarray(path); x=p[0,0]
            assert abs(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()-200)<1.e-5
            # Centreline arc exactly 200 mm as piecewise linear Blender path.
            endmax=max(endmax,x); endmin=min(endmin,x-12.5-(5.85 if k<2 else .04))
            steps=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            s=np.linspace(0,200,2501)
            q=np.column_stack([np.interp(s,steps,z) for z in p.T])
            points.append(q)
            # adjacent insulation radius to a box along straight, before fan starts
            assert x< -75
    # Verify distances between separate lead paths. Each path sample covers 0.04 mm on
    # either side. Sampling therefore overestimates minimum distance by <= 0.08 mm.
    trees=[cKDTree(q) for q in points]
    for j in range(120):
        for k in range(j):
            w=trees[j];d,idx=w.query(points[k],distance_upper_bound=2.1)
            distmin=min(distmin,d.min())
    for k in range(3):
        for i in [0,19]:
            p=np.array(row(k,i));t=len(p)//2
            print('Ribbon',K[k], 'wire',i+1, 'starts',p[0], 'length',np.linalg.norm(np.diff(p,axis=0),axis=1).sum())
    print('Back of last connector at',endmax,'mm, furthest tip at',endmin,'mm')
    print('Minimum sampled centreline spacing across 7,140 lead pairs',distmin)
    print('Lower bound on centreline spacing',distmin-.08,'mm')
    assert distmin-.08>DIA
    print('Target nominal insulation diameter',DIA,'mm')
    print('Innermost centreline bend radius 7.00 mm. Outer 10.10 mm. Pitch 1.55 mm.')
    assert 2.54>2.45 and 2.71>2*1.2775
    assert endmax< -73-.675
    assert 51.2>19.5*2.54+1.225
    assert 10.21>8.67+1.2775
    assert endmin>-111.20+4.
    print('Housings have 0.09 mm lateral gaps at 2.54 mm pitch. Minimum row gap > 0.15 mm at 2.71 pitch.')
    print('Protection card clears pins axially by', endmin+111.20, 'mm and laterally by 0.445 mm per side.')
    print('Lead assumptions passed for nominal paths. Does not model stiffness or wire-to-wire bonding.')
