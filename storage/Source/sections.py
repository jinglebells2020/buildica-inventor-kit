#!/usr/bin/env python3
"""Audit binary STLs in mm. Usage: python sections.py /path/to/directory [--csv report.csv].
Requires NumPy, SciPy and VTK. No changes are made to source models.
Checks topology and common FDM geometry issues, not printer-specific performance.
"""
from pathlib import Path
import argparse, csv, struct, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkCommonCore import vtkLogger
vtkLogger.SetStderrVerbosity(vtkLogger.VERBOSITY_WARNING)
from vtkmodules.vtkFiltersCore import vtkCutter
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkCommonExecutionModel import vtkAlgorithm
from vtkmodules.util.numpy_support import vtk_to_numpy

def tri_data(path):
    bs = path.read_bytes()
    if len(bs) < 84: raise ValueError('binary header missing')
    n = struct.unpack_from('<I',bs,80)[0]
    if len(bs)!=84+50*n or n<1: raise ValueError(f'invalid binary STL size or empty file ({n} records)')
    dtype = np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attr','<u2')])
    t = np.frombuffer(bs,dtype=dtype,offset=84)['vertices'].astype(float)
    if not np.isfinite(t).all(): raise ValueError('non-finite vertex')
    return t

def components(n,e):
    graph = coo_matrix((np.ones(len(e),dtype=np.int8),e.T),shape=(n,n))
    return int(connected_components(graph,directed=False,return_labels=False))

def cross_sections(path,z_levels):
    lo,hi = z_levels[0],z_levels[-1]
    if hi<=lo: raise ValueError('zero or negative height')
    reader = vtkSTLReader()
    reader.SetFileName(str(path))
    reader.MergingOn()
    reader.Update()
    plane = vtkPlane()
    plane.SetNormal(0,0,1)
    cut = vtkCutter()
    cut.SetCutFunction(plane)
    cut.SetInputConnection(reader.GetOutputPort())
    cut.SetOutputPointsPrecision(vtkAlgorithm.DOUBLE_PRECISION)
    cut.SetValue(0,0.)
    checks, errors = [], []
    for z in np.arange(0.1,hi,0.2):
        if not lo<z<hi: continue
        # Avoid cuts exactly on vertex planes, where the contour is ambiguous.
        if np.min(np.abs(z_levels-z))<1e-5:
            delta = min(0.001,(hi-z)/10,(z-lo)/10)
            z = max([z+delta,z-delta,z+delta*.51,z-delta*.51],key=lambda x: np.min(np.abs(z_levels-x)))
        plane.SetOrigin(0,0,float(z))
        cut.Update()
        pd=cut.GetOutput()
        segs = pd.GetLines()
        if not segs.GetNumberOfCells():
            errors.append(f'empty section at {z:g}')
            continue
        offsets=vtk_to_numpy(segs.GetOffsetsArray())
        if np.any(np.diff(offsets)!=2):
            errors.append(f'unexpected polyline at {z:g}')
            continue
        pts = vtk_to_numpy(pd.GetPoints().GetData())
        ls = vtk_to_numpy(segs.GetConnectivityArray()).reshape(-1,2)
        # Cutter output may contain duplicate point records at shared triangle edges.
        _, idx = np.unique(np.round(pts[:,:2],7),axis=0,return_inverse=True)
        edges = idx.ravel()[ls]
        edges = edges[edges[:,0]!=edges[:,1]]
        _,inv = np.unique(edges,return_inverse=True)
        edges = inv.reshape(-1,2)
        deg = np.bincount(edges.ravel())
        if not len(deg) or np.any(deg!=2) or len(np.unique(np.sort(edges,axis=1),axis=0))!=len(edges):
            errors.append(f'non-loop section at {z:g}')
            continue
        checks.append(f'{z:g}={components(len(deg),edges)}')
    return ' '.join(checks),errors

def audit(path):
    t=tri_data(path)
    v,idx=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    f=idx.reshape(-1,3)
    lo,hi = np.min(v,axis=0),np.max(v,axis=0)
    cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    volume = float(np.sum((t[:,0]-lo)*cross)/6.)
    errors=[]
    def mark(n,name):
        if n: errors.append(f'{n} {name}')
    mark(np.count_nonzero(np.linalg.norm(cross,axis=1)<1e-12),'degenerate triangles')
    mark(len(f)-len(np.unique(np.sort(f,axis=1),axis=0)),'duplicate triangles')
    edges = np.stack((f,np.roll(f,-1,axis=1)),axis=-1).reshape(-1,2)
    key,idx,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
    idx=idx.ravel()
    mark(np.sum(cnt==1),'boundary edges')
    mark(np.sum(cnt>2),'non-manifold edges')
    sums=np.bincount(idx,weights=np.where(edges[:,0]<edges[:,1],1,-1))
    bad=np.sum((cnt==2)&(sums!=0))
    mark(bad,'edge winding conflicts')
    shells=None
    if np.all(cnt==2):
        pairs=np.argsort(idx).reshape(-1,2)
        shells=components(len(f),pairs//3)
        if shells!=1: errors.append(f'{shells} disconnected shells')
        if not bad:
            # Every half-edge ending at vertex i has an opposite starting at i.
            # Moving to the next one in the adjoining triangle traces that vertex's fan.
            # Multiple fans per vertex would indicate a pinched non-manifold point.
            twins=np.empty(len(edges),dtype=np.int64)
            twins[pairs[:,0]]=pairs[:,1]
            twins[pairs[:,1]]=pairs[:,0]
            nxt=twins//3*3+(twins%3+1)%3
            nfans=components(len(edges),np.column_stack((np.arange(len(edges)),nxt)))
            mark(nfans-len(v),'extra vertex fans')
    if volume<=0: errors.append('non-positive signed volume')
    if abs(lo[2])>1e-5: errors.append(f'base not on Z=0 ({lo[2]:g})')
    cuts=''
    if not errors:
        cuts, errs=cross_sections(path,np.unique(v[:,2]))
        errors.extend(errs)
    return dict(x_mm=round(float(hi[0]-lo[0]),5),y_mm=round(float(hi[1]-lo[1]),5),
                z_mm=round(float(hi[2]-lo[2]),5),min_z_mm=round(float(lo[2]),7),
                volume_mm3=round(volume,5),triangles=len(t),shells=shells,section_height_mm_and_loop_count=cuts,
                result='FAIL' if errors else 'PASS',issues=' / '.join(errors))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--csv',type=Path)
    args=p.parse_args()
    files=([args.folder] if args.folder.is_file() else sorted(file for file in args.folder.rglob('*') if file.is_file() and file.suffix.lower()=='.stl'))
    if not files: p.error('no STL files found')
    records=[]
    for path in files:
        name=path.name if path==args.folder else str(path.relative_to(args.folder))
        try: row=audit(path)
        except Exception as ex: row=dict(result='FAIL',issues=f'{type(ex).__name__} {ex}')
        records.append(dict(file=name,**row))
        dims=' x '.join(str(row.get(k,'?')) for k in ['x_mm','y_mm','z_mm'])
        print(f"{row['result']} {name} | {dims} mm | {row.get('volume_mm3','?')} mm³ | {row.get('triangles','?')} triangles | {row.get('section_height_mm_and_loop_count','')} {row['issues']}")
    if args.csv:
        col=['file','x_mm','y_mm','z_mm','min_z_mm','volume_mm3','triangles','shells','section_height_mm_and_loop_count','result','issues']
        with args.csv.open('w',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=col)
            w.writeheader()
            w.writerows(records)
    n=sum(row['result']=='PASS' for row in records)
    print(f'{n}/{len(records)} passed. Each section is shown as height in mm = closed loop count.')
    return 0 if n==len(records) else 1
if __name__=='__main__':
    sys.exit(main())
