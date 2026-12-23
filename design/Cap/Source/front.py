"""Create the metric face and A4 tiled print. Run python front.py with Inkscape on PATH.
Python packages: reportlab, fonttools and pymupdf. Uses cap.py and supplied Buildica vector art.
"""
from pathlib import Path
from io import BytesIO
import math, tempfile, subprocess, os, sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from fontTools.ttLib import TTFont as Ft
from fontTools.varLib.instancer import instantiateVariableFont
import fitz
S=Path(__file__).resolve().parent/'Reverse'
A=S.parent.parent/'Artwork'; A.mkdir(exist_ok=True)
W=304.8; H=228.6; R=5
LONG=(65,239.8)
SLOTS=[(x,y,10.6,3.6) for x in LONG for y in [5.5,H-5.5]]+[(x,H/2,3.6,10.6) for x in (5.5,W-5.5)]
P='#F3EED6';K='#16140F';B='#3D3A31';M='#565247';AUX='#857F72';L='#CFC4A0';L2='#DDD4B2';C='#A12B1B';I='#3D3A31';T='#EE4F2E';Y='#FFD92E';Y2='#FFEB85';SHEET='#FFFBEA'
fm.registerFont(TTFont('Mono',str(S.parent/'GeistMono-Bold.ttf')))
for name,n in [('Grotesque',600),('Title',800)]:
  v=Ft(str(S/'BricolageGrotesque-Variable.ttf'))
  fo=instantiateVariableFont(v,dict(wght=n,wdth=100,opsz=18 if n==600 else 48))
  for k in (1,4,6,16):
    if fo['name'].getDebugName(k):fo['name'].setName('Bricolage-'+str(n),k,3,1,0x409)
  out=BytesIO();fo.save(out);out.seek(0);fm.registerFont(TTFont(name,out))
def label(x,y,s,size=3.3,font='Mono',col=K,a='c'):
  w=fm.stringWidth(str(s),font,size)
  c.setFont(font,size);c.setFillColor(col)
  x-=w*(.5 if a=='c' else 1 if a=='r' else 0)
  c.drawString(x,h-y,str(s))
def line(x,y,x1,y1,t=.2,k=K):
  c.setLineWidth(t);c.setStrokeColor(k);c.line(x,h-y,x1,h-y1)
def box(x,y,w,d,col,r=0):
  c.setFillColor(col);c.roundRect(x,h-y-d,w,d,r,stroke=0,fill=1)
def dot(x,y,r,col):
  c.setFillColor(col);c.circle(x,h-y,r,stroke=0,fill=1)
tomato='--red' in sys.argv
filename='Front-metric-tomato' if tomato else 'Front-metric'
def paper():
 from cap import draw,clean,brand,polylist
 box(0,0,W,H,T if tomato else Y,R)
 artwork=clean(draw().difference(brand()))
 c.setFillColor(K)
 path=c.beginPath()
 for p in polylist(artwork):
  for ring in [p.exterior]+list(p.interiors):
   pts=[(x+W/2,y+H/2) for x,y in list(ring.coords)[:-1]]
   path.moveTo(*pts[0])
   for v in pts[1:]:path.lineTo(*v)
   path.close()
 c.drawPath(path,fill=1,stroke=0,fillMode=0)
 for x,y,w,d in SLOTS:
  c.setFillColor('#FFFFFF');c.setStrokeColor(P);c.setLineWidth(.1)
  c.rect(x-w/2,h-y-d/2,w,d,stroke=1,fill=1)
def pg(path,size,title):
  global c,h
  h=size[1]/mm
  c=Canvas(str(path),pagesize=size,pageCompression=1)
  c.setTitle(title);c.setAuthor('Buildica')
def start():
  c.scale(mm,mm);c.setLineCap(0)
def asset(path,x,y,ht):
  target=tmp/(path.stem+'.pdf')
  subprocess.run(['inkscape',str(path),'--export-area-page','--export-filename='+str(target)],check=True,env=dict(os.environ,XDG_CACHE_HOME=str(tmp),INKSCAPE_PROFILE_DIR=str(tmp/'inkscape')))
  pdf=fitz.open(target)
  wt=ht*pdf[0].rect.width/pdf[0].rect.height
  base[0].show_pdf_page(fitz.Rect(x*mm,y*mm,(x+wt)*mm,(y+ht)*mm),pdf,0)
def tiled():
  pg(tmp/'tiled.pdf',A4,'Buildica   /   Metric grid   /   Two A4 sheets')
  for i in range(2):
    start()
    label(28.8,14.8,'Buildica',6.4,'Title',K,'l')
    label(181.2,14.8,('LEFT   /   1 OF 2','RIGHT   /   2 OF 2')[i],3.58,'Mono',K,'r')
    label(28.8,22.4,'Front face  •  A4  •  Print both sheets at 100%  •  No scaling',3.8,'Grotesque',M,'l')
    # White-space trim marks. The artwork seam runs down the centre of the 12 inch width.
    for x,sg in [(28.8,-1),(181.2,1)]:
      for y,ss in [(34.2,-1),(262.8,1)]:
        line(x+sg*.9,y,x+sg*4.6,y,.2,K);line(x,y+.9*ss,x,y+4.6*ss,.2,K)
    x=181.2 if i==0 else 28.8
    for y in [59.6,148.5,237.4]:line(x,y,x+(4.5 if i==0 else -4.5),y,.21,I)
    line(28.8,272,128.8,272,.17,K)
    for x in [28.8,128.8]:line(x,270.6,x,273.4,.2,K)
    label(132.8,273,'100 mm CHECK',3.1,'Mono',K,'l')
    if i==0:
      msg=['Check both 100 mm bars. Trim the paper at the marks and follow the curves.',
           'Open the six white slots in the paper. Keep the plastic openings clear.']
    else:
      msg=['Bond the lid halves first. Centre the paper on the assembled lid, printed side out.',
           'Match the grid lines at the middle join before sticking the sheets down.']
    for j,s in enumerate(msg):label(28.8,279.7+j*5.0,s,3.58,'Grotesque',B,'l')
    c.showPage()
  c.save()
  til=fitz.open(tmp/'tiled.pdf')
  for i in range(2):
    til[i].show_pdf_page(fitz.Rect(28.8*mm,34.2*mm,181.2*mm,262.8*mm),base,0,clip=fitz.Rect(i*432,0,(i+1)*432,648),keep_proportion=False)
  til.save(A/(filename+'-A4.pdf'),garbage=4,deflate=True)
with tempfile.TemporaryDirectory() as folder:
  tmp=Path(folder)
  pg(tmp/'art.pdf',(864,648),'Buildica   /   Metric grid   /   12 × 9 in')
  start();paper();c.showPage();c.save()
  base=fitz.open(tmp/'art.pdf')
  asset(S.parent/'logo.svg',175.9,54.3-93*952/4034/2,93*952/4034)

  base.save(A/(filename+'.pdf'),garbage=4,deflate=True)
  tiled()
  if len(sys.argv)>1 and not sys.argv[1].startswith('--'):base[0].get_pixmap(dpi=200).save(sys.argv[1])
