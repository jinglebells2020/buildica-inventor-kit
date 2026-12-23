import sys,traceback,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
output=root/'Components'
wanted=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for k in (wanted or keys):
 try:
  s=fresh()
  importlib.import_module(mods[k]).build(k)
  name=k+' '+rows[keys.index(k)]['Component']
  o=combine(name)
  p=bounds([o]);print('SAVED',k,p.min(0),p.max(0),len(o.data.vertices),flush=True)
  b.data.libraries.write(str(d/'lib'/(k+'.blend')),{o},fake_user=True,compress=True)
  saveglb(output/'GLB'/(k+'.glb'),[o])
  eye=(.48,-1.15,1.58)
  if k=='P05':eye=(1.5,-.8,.86)
  if k in ['P25','P38a','P38b','P14','P13','P03','P24','P26','P33','P39','P45']:eye=(.68,-1.37,.93)
  if k.startswith('P17'):eye=(.26,-1.32,1.42)
  if k=='P09':eye=(.44,-1.28,1.33)
  if k=='P04':eye=(1.35,-.55,.94)
  photo(output/'Renders'/(k+'.jpg'),[o],eye,w=756,h=528,samples=10,extra=1.16)
 except Exception as e:
  traceback.print_exc()
  print('FAILURE',k,repr(e),flush=True)
