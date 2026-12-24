"""The pictures drawn by the GSX-80 sample programs."""
import json,math,os
F=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hershey.json')))
SIMPLEX,COMPLEX,ITALIC,SSCRIPT,SCRIPT=(F[k] for k in ('simplex','complex','italic','script_simplex','script_complex'))

K=1     # dots per unit of x: 1 = 280x192, 2 = 560x192 (set by build.use)

class Pic:
    """A picture in 280x192 units, y down.  p holds polylines in dots, or (x,y,text)."""
    def __init__(s): s.p=[]
    def pl(s,*q):
        q=[(int(round(x*K)),int(round(y))) for x,y in q]; r=[q[0]]
        for a in q[1:]:
            if a!=r[-1]: r.append(a)
        if len(r)==1: r=r*2
        while len(r)>1: s.p.append(r[:50]); r=r[49:]
    def box(s,l,t,r,b): s.pl((l,t),(r,t),(r,b),(l,b),(l,t))
    def dash(s,a,b,on=4,off=3):
        L=math.dist(a,b); f=lambda t:(a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L); t=0
        while t<L: s.pl(f(t),f(min(L,t+on-1))); t+=on+off
    def width(s,F,t,sx): return sum((ord(g[1])-ord(g[0]))*sx for g in (F[ord(c)-32] for c in t))
    def text(s,F,t,x,base,sx,sy=None):   # base = baseline y, Hershey baseline at +9
        sy=sy or sx
        for c in t:
            g=F[ord(c)-32]; l=ord(g[0])-82; r=ord(g[1])-82
            for k in g[2:].split(' '):
                if k: s.pl(*[(x+(ord(k[i])-82-l)*sx,base+(ord(k[i+1])-82-9)*sy) for i in range(0,len(k)-1,2)])
            x+=(r-l)*sx
        return x
    def small(s,t,x,y,pitch=5,align=0):   # y = top of capitals
        if K==2:                          # the driver's 8x8 font: 4 units a letter, not 5
            s.p.append((round((x+align*len(t))*2),y+6,t)); return   # align: 0 left, .5 centre, 1 right
        for c in t:
            G=SMALL.get(c)
            if G:
                on={(i,j) for j,row in enumerate(G) for i,ch in enumerate(row) if ch=='#'}; todo=set(on)
                while todo:
                    best=[]; x=round(x)
                    for (i,j) in todo:
                        for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
                            r=[(i,j)]
                            while (r[-1][0]+dx,r[-1][1]+dy) in todo: r.append((r[-1][0]+dx,r[-1][1]+dy))
                            if len(r)>len(best): best=r
                    todo-=set(best); s.pl((x+best[0][0],y+best[0][1]),(x+best[-1][0],y+best[-1][1]))
            x+=pitch
    def hatch(s,l,t,r,b,sp):
        for c in range(l+t,r+b+1):   # x+y=c  ('/')
            if c%sp==0:
                x0=max(l,c-b); x1=min(r,c-t)
                if x1>x0: s.pl((x0,c-x0),(x1,c-x1))
# Small lettering: 4 pixels wide, one row per word, '#' = lit.
RAW='''
0 .##. #..# #..# #..# #..# .##.
1 .#.. ##.. .#.. .#.. .#.. ###.
2 .##. #..# ...# ..#. .#.. ####
3 ###. ...# .##. ...# ...# ###.
4 #..# #..# #### ...# ...# ...#
5 #### #... ###. ...# ...# ###.
6 .##. #... ###. #..# #..# .##.
7 #### ...# ..#. ..#. .#.. .#..
8 .##. #..# .##. #..# #..# .##.
9 .##. #..# #..# .### ...# .##.
. .... .... .... .... .... .#..
- .... .... .... ###. .... ....
$ ..#. .### #.#. .### ###. ..#.
A .##. #..# #..# #### #..# #..#
B ###. #..# ###. #..# #..# ###.
C .### #... #... #... #... .###
D ###. #..# #..# #..# #..# ###.
E #### #... ###. #... #... ####
F #### #... ###. #... #... #...
I ###. .#.. .#.. .#.. .#.. ###.
J ...# ...# ...# ...# #..# .##.
M #..# #### #### #..# #..# #..#
N #..# ##.# ##.# #.## #.## #..#
O .##. #..# #..# #..# #..# .##.
P ###. #..# #..# ###. #... #...
R ###. #..# #..# ###. #.#. #..#
S .### #... .##. ...# ...# ###.
T ###. .#.. .#.. .#.. .#.. .#..
U #..# #..# #..# #..# #..# .##.
X #..# #..# .##. .##. #..# #..#
Y #.#. #.#. #.#. .#.. .#.. .#..
' .#.. .#.. .... .... .... ....
, .... .... .... .... .#.. .#.. #...
= .... .... ###. .... ###. ....
a .... .... .### #..# #..# .###
b #... #... ###. #..# #..# ###.
c .... .... .### #... #... .###
d ...# ...# .### #..# #..# .###
e .... .... .##. #.## ##.. .###
g .... .... .### #..# #..# .### ...# .##.
h #... #... ###. #..# #..# #..#
i .#.. .... .#.. .#.. .#.. .#..
l .#.. .#.. .#.. .#.. .#.. .#..
m .... .... #.## #### #..# #..#
n .... .... ###. #..# #..# #..#
o .... .... .##. #..# #..# .##.
p .... .... ###. #..# #..# ###. #... #...
r .... .... #.## ##.. #... #...
s .... .... .### ##.. ..## ###.
t .#.. .#.. ###. .#.. .#.. ..#.
u .... .... #..# #..# #..# .###
v .... .... #..# #..# .##. .##.
w .... .... #..# #..# #### #.##
x .... .... #..# .##. .##. #..#
y .... .... #..# #..# #..# .### ...# .##.
< ..#. .#.. #... #... .#.. ..#.
> #... .#.. ..#. ..#. .#.. #...
'''
SMALL={l[0]:l[2:].split() for l in RAW.strip().split('\n')}
def rose():
    """16 points on a circle, every pair joined."""
    p=Pic(); P=[(140+103*math.sin(k*math.pi/8),96-94*math.cos(k*math.pi/8)) for k in range(16)]
    for i in range(16):
        for j in range(i+1,16): p.pl(P[i],P[j])
    return p
def lissa():
    """Lines joining (sin 3t, cos t) to (-sin 9t / 2, cos 9t / 2)."""
    p=Pic(); n=180*K
    for k in range(n):
        t=2*math.pi*k/n
        p.pl((139.5+139*math.sin(3*t),95.5-95*math.cos(t)),(139.5-69.5*math.sin(9*t),95.5-47.5*math.cos(9*t)))
    return p
def strings():
    """The two FOR loops printed in the picture, clipped to 640x480."""
    p=Pic(); X=lambda x:x*279/640; Y=lambda y:191-y*191/480
    for i in range(1,641,10):
        for x,e in ((i,640),(640-i,0)):          # (x,0) to (e,i)
            y=min(i,480); p.pl((X(x),Y(0)),(X(x+(e-x)*y/i),Y(y)))
    for x,a,b in ((27,'i,0','640,i'),(143,'640-i,0','0,i')):
        for k,t in enumerate(['FOR i=1 TO 640 STEP 10',"  SET BEAM 'OFF'",'  SET POSITION '+a,"  SET BEAM 'ON'",'  SET POSITION '+b,'NEXT i']): p.small(t,x,3+8*k)
    return p
def axes():
    """JUSTIFY STATEMENT page of DEMOGRAF."""
    p=Pic(); p.small('JUSTIFY STATEMENT',2,18); L,B=56,148; p.pl((L,40),(L,B),(222,B))
    for k in range(4):
        y=40+36*k; p.pl((L-14,y),(L,y)); p.small(str(80-20*k),L-26,y-3,align=1)
        if k: x=L+55*k+k//3; p.pl((x,B),(x,B+9)); p.small(str(20+20*k),x-5,B+12,align=.5)
    p.small('20',L-5,B+12,align=.5)
    return p
def bars():
    """Bar chart as GSX calls (opcode, points, integers): text, line styles and fills by the driver."""
    M=32767; L,B,R,T=5000,5000,31000,27500
    line=lambda *p:(6,p,()); text=lambda x,y,t:(8,[(x,y)],[ord(c) for c in t]); attr=lambda op,v:(op,(),[v])
    box=lambda l,b,r,t:line((l,b),(r,b),(r,t),(l,t),(l,b))
    c=[box(0,0,M,M),(12,[(0,1000)],()),text(7000 if K==1 else 11000,30000,'GSX-80 ON THE CP/M CARD'),line((L,T),(L,B),(R,B))]
    for k in range(6):
        y=B+k*4200; c+=[line((L-500,y),(L,y)),text(1200 if K==1 else 2600,y-400,'%3d'%(k*20))]
        if k: c+=[attr(15,3),line((L,y),(R,y)),attr(15,1)]        # 15 = line style
    for k,(v,n) in enumerate([(35,'JAN'),(50,'FEB'),(42,'MAR'),(68,'APR'),(80,'MAY'),(95,'JUN')]):
        l=L+900+k*4250; r=l+2900; t=B+v*210                       # 23/24 = fill style/index, 9 = filled area
        c+=[attr(23,3 if k%2 else 2),attr(24,k+1),(9,[(l,B),(r,B),(r,t),(l,t)],()),box(l,B,r,t),text(l+(300 if K==1 else 750),2800,n)]
    return c
def chart():
    """Modelled on a DR Graph screen; the values are read off the picture."""
    p=Pic(); p.box(0,0,279,191)
    t='SGM Incorporated'; w=p.width(ITALIC,t,.62); p.text(ITALIC,t,140-w/2,15,.62,.54)
    t='Operating Revenue'; w=p.width(SIMPLEX,t,.42); p.text(SIMPLEX,t,140-w/2,31,.42,.42)
    p.small('$ Millions',6,30)
    L,R,T,B=40,256,41,167; p.box(L,T,R,B); Y=lambda v:B-(v+100)*(B-T)/350
    for v in range(-100,251,50):
        s='%.2f'%v; y=round(Y(v)); p.small(s,L-3-5*len(s),y-3 if v<250 else y-2,align=1)
        if -100<v<250: p.pl((L,y),(L+5,y))
    rev=[20,30,38,45,55,75,98,124,154,170,190,215]; ex=[-41,-55,-60,-62,-65,-67,-72,-78,-84,-89,-93,-100]; op=[-20,-25,-21,-17,-10,9,28,47,70,81,97,117]
    xs=[L+9+17*k for k in range(12)]; z=round(Y(0))
    for k,x in enumerate(xs):
        r,e=round(Y(rev[k])),round(Y(ex[k])); p.box(x,r,x+13,z); p.pl((x,z),(x,e),(x+13,e),(x+13,z))
        p.hatch(x+1,r+1,x+12,z-1,6); p.hatch(x+1,z+1,x+12,e-1,3); p.small('MAMJJASONDJF'[k],x+5,B+4,align=-1); p.pl((x+6,B),(x+6,B-3))
    p.pl(*[(x+6,Y(v)) for x,v in zip(xs,op)])
    p.box(52,48,66,53); p.hatch(53,49,65,52,3); p.small('Expenses',70,48)
    p.box(52,57,66,62); p.hatch(53,58,65,61,6); p.small('Revenue',70,57); p.pl((52,69),(66,69)); p.small('Operating Revenue',70,66)
    p.small('1985',137,177+K,align=.5); p.small('Press <RETURN> to continue',3,183)
    return p
def draw():
    """Modelled on a DR Draw screen."""
    p=Pic(); W=279; p.pl((0,0),(W,0),(W,191),(0,191),(0,0)); p.pl((0,10),(W,10)); p.pl((0,16),(W,16)); p.pl((0,17),(W,17))
    for k,t in enumerate(['Add','Change','Select','Move','Copy','Undelete','Delete']):
        a=k*W/7; p.small(t,round(a+W/14-len(t)*2.5+1),2,5 if len(t)<8 else 4.75,align=.5)
        if k: p.pl((a-(k==5),0),(a-(k==5),10))
    for y in range(26,190,8):
        for x in range(8,276,8): p.pl((x,y),(x,y))
    p.small('This is a sample DR Draw picture.',26,43)
    p.pl((10,76),(18,68),(42,68),(50,76),(27,112))
    n=36; p.pl(*[(97+23*math.sin(2*math.pi*k/n),90+22*math.cos(2*math.pi*k/n)) for k in range(n+1)])
    for a,b in(((73,67),(121,67)),((121,67),(121,113)),((121,113),(73,113)),((73,113),(73,67))): p.dash(a,b,2,2)
    for x in(73,121):
        for y in(67,113): p.pl((x-2,y-2),(x+2,y+2)); p.pl((x-2,y+2),(x+2,y-2)); p.pl((x-2,y),(x+2,y))
    z=[(152,53),(128,53),(128,68),(152,68),(152,83),(128,83),(128,98),(152,98),(152,113),(128,113),(152,53)]
    for a,b in zip(z,z[1:]): p.dash(a,b)
    p.text(COMPLEX,'Font B',171,88,.66); p.text(SIMPLEX,'Font A',171,113,.62)
    p.text(SSCRIPT,'Font C',10,162,.42); p.text(SCRIPT,'Font C',52,156,.62); p.text(SCRIPT,'Font C',118,152,1.15)
    return p
