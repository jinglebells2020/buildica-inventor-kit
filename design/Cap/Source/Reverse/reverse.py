"""Create the inch face and A4 tiled print. Run python reverse.py with Inkscape on PATH.
Python packages: reportlab, fonttools and pymupdf. Uses supplied Buildica vector art.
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
S=Path(__file__).resolve().parent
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
def paper():
  # 11 by 7 inch field. Origin is the bottom left intersection.
  box(0,0,W,H,P,R)
  x0=12.7;x1=W-x0;y0=206.9;y1=y0-177.8
  # Nominal 10 intervals for headers at 2.54 mm pitch.
  box(70.4,11.3,33,8.4,Y,1.2)
  label(86.9,17.6,'Inch grid',6.7,'Title')
  label(125.6,14.5,'1 in = 25.4 mm',3.8)
  label(125.6,19.4,'1/4 IN SQUARES',2.72,'Mono',M)
  for i in range(11):
    x=180+(i-5)*2.54
    dot(x,13,.92,K); dot(x,13,.39,Y if i in (0,10) else P)
  label(180,19.4,'0.1 IN PIN SPACING',2.72,'Mono',M)
  label(274,13.9,'Measure only',5.85,'Title',K,'r')
  label(274,19.2,'Keep blades off the lid.',3.57,'Grotesque',M,'r')
  for j in range(1,44):
    x=x0+j*6.35
    shade,wt=(M,.25) if j%4==0 else (AUX,.15) if j%2==0 else (L,.14)
    line(x,y0,x,y1,wt,shade)
  for j in range(1,28):
    y=y0-j*6.35
    shade,wt=(M,.25) if j%4==0 else (AUX,.15) if j%2==0 else (L,.14)
    line(x0,y,x1,y,wt,shade)
  for i in range(1,11):
    for j in range(1,7):
      dot(x0+25.4*i,y0-25.4*j,.43,K)
  # 90 degree protractor. Major angles continue to grid edge.
  def at(d,r):
    a=math.radians(d)
    return x0+math.cos(a)*r,y0-math.sin(a)*r
  r=70
  c.setStrokeColor(C);c.setLineWidth(.32);c.arc(x0-r,h-y0-r,x0+r,h-y0+r,0,90)
  for d in range(1,90):
    tick=4.5 if d%15==0 else 3.4 if d%5==0 else 1.5
    line(*at(d,r-tick),*at(d,r),.28 if d%5==0 else .18,I)
  for d in [15,30,45,60,75]:
    a=math.radians(d);major=d in (30,45,60)
    reach=min((x1-x0)/math.cos(a),(y0-y1)/math.sin(a))
    line(x0,y0,*at(d,r),.33 if major else .22,C)
    if major:
      c.setDash([2.3,1.55])
      line(*at(d,r),*at(d,reach),.21,C)
      c.setDash([])
    x,y=at(d,r+6.7)
    dot(x,y,5.05,Y2 if major else P)
    label(x,y+1.31,f'{d}°',3.76,'Mono',I)
  for n in range(177):
    t=(5 if n%16==0 else 3.8 if n%8==0 else 2.85 if n%4==0 else 1.9 if n%2==0 else 1.2)
    x=x0+n*25.4/16
    line(x,y0,x,y0+t,.33 if n%16==0 else .19,K)
    if n%2==0: line(x,y1,x,y1-.73*t,.25 if n%16==0 else .16,K)
    if n%16==0:label(x,y0+10.3,n//16,4.95)
  for n in range(113):
    y=y0-n*25.4/16
    t=(4.4 if n%16==0 else 3.3 if n%8==0 else 2.6 if n%4==0 else 1.9 if n%2==0 else 1.15)
    for x,sg in [(x0,-1),(x1,1)]:
      line(x,y,x+sg*t,y,.27 if n%16==0 else .165,K)
      if n%16==0:label(x+sg*7.85,y+1.46,n//16,4.15)
  c.setStrokeColor(K);c.setLineWidth(.4);c.rect(x0,h-y0,x1-x0,y0-y1,stroke=1,fill=0)
  dot(x0,y0,1.38,K);dot(x0,y0,.98,T);dot(x0,y0,.34,P)
  # Small caption inside the slot-free centre.
  label(140,224.1,'1/16 IN TICKS',2.98,'Mono',M,'r')
  label(164.8,224.1,'1° STEPS',2.98,'Mono',M,'l')
  # The six outlines align to the existing apertures in the printed cap.
  for x,y,w,d in SLOTS:
    c.setFillColor('#FFFFFF');c.setStrokeColor(AUX);c.setLineWidth(.12)
    c.rect(x-w/2,h-y-d/2,w,d,fill=1,stroke=1)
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
  pg(tmp/'tiled.pdf',A4,'Buildica   /   Inch grid   /   Two A4 sheets')
  for i in range(2):
    start()
    label(28.8,14.8,'Buildica',6.4,'Title',K,'l')
    label(181.2,14.8,('LEFT   /   1 OF 2','RIGHT   /   2 OF 2')[i],3.58,'Mono',K,'r')
    label(28.8,22.4,'Reverse face  •  A4  •  Print both sheets at 100%  •  No scaling',3.8,'Grotesque',M,'l')
    # White-space trim marks. The seam runs through the half-inch at x=5.5 in.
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
  til.save(A/'Reverse-inches-A4.pdf',garbage=4,deflate=True)
with tempfile.TemporaryDirectory() as folder:
  tmp=Path(folder)
  pg(tmp/'art.pdf',(864,648),'Buildica   /   Inch grid   /   12 × 9 in')
  start();paper();c.showPage();c.save()
  base=fitz.open(tmp/'art.pdf')
  asset(S.parent/'logo.svg',10.6,8.06,10.28)
  asset(S/'filo-b.svg',281.45,4.9,16.6)
  base.save(A/'Reverse-inches.pdf',garbage=4,deflate=True)
  tiled()
  if len(sys.argv)>1:base[0].get_pixmap(dpi=200).save(sys.argv[1])
