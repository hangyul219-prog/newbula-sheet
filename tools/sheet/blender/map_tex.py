# an old chart, invented: coastline from fractal noise, ink hatching, mountains, forests, sea lanes, a compass rose
import numpy as np,cv2,math,random,cairocffi as cr
W,H=1920,1080;random.seed(5)
def fbm(seed,beta=2.2,w=W,h=H):
    r=np.random.default_rng(seed);fy=np.fft.fftfreq(h)[:,None]*h;fx=np.fft.rfftfreq(w)[None]*w;f=np.hypot(fx*h/w,fy);f[0,0]=1;a=f**(-beta/2-.35);a[f<1.2]*=.5;a[0,0]=0
    n=np.fft.irfft2(a*np.exp(1j*r.uniform(0,2*np.pi,a.shape)),s=(h,w));n-=n.mean();return (n/n.std()).astype(np.float32)
y,x=np.mgrid[0:H,0:W].astype(np.float32);u=x/W;v=y/H
blob=lambda cx,cy,rx,ry:1-np.sqrt(((u-cx)/rx)**2+((v-cy)/ry)**2)
land=np.maximum.reduce([blob(.36,.42,.26,.36),blob(.82,.30,.20,.30),blob(.70,.86,.15,.17),blob(.10,.92,.15,.20),blob(.55,.10,.07,.09)])*1.5+fbm(21)*.42+.02
m=(land>0).astype(np.uint8)
for v0 in(1,0):
    n_,lb,stt,_=cv2.connectedComponentsWithStats((m==v0).astype(np.uint8),connectivity=4)
    for q in range(1,n_):
        if stt[q,4]<(420 if v0 else 2600):m[lb==q]=1-v0
land=np.where((m==1)&(land<=0),.02,land);d_out=cv2.distanceTransform(1-m,cv2.DIST_L2,5);d_in=cv2.distanceTransform(m,cv2.DIST_L2,5)
paper=np.zeros((H,W,3),np.float32);st=fbm(3,2.4);st2=fbm(9,1.2);c0=np.array([112,164,196],np.float32);c1=np.array([70,112,146],np.float32) # BGR
t=np.clip(.45+.22*st+.05*st2,0,1)[...,None];paper=c0*(1-t)+c1*t
sea=np.clip(d_out/26,0,1)[...,None];paper=np.where(m[...,None]==0,paper*(np.array([.90,.83,.74],np.float32)*sea+np.array([.74,.66,.58],np.float32)*(1-sea)),paper*np.clip(1.10-.20*np.exp(-d_in/16),0,1.2)[...,None])
hyp=np.clip((land-.35)/1.1,0,1)[...,None];paper=np.where(m[...,None]==1,paper*(1-hyp*.16),paper)
im=np.clip(paper,0,255).astype(np.uint8)
s=cr.ImageSurface(cr.FORMAT_ARGB32,W,H);g=cr.Context(s);g.set_line_cap(cr.LINE_CAP_ROUND);g.set_line_join(cr.LINE_JOIN_ROUND);ink=lambda a:g.set_source_rgba(.17,.09,.045,a)
# sea lanes (rhumb lines) under everything
roses=[(1420,560),(180,250),(800,820)]
for rx,ry in roses:
    for k in range(32):a=k*math.pi/16;g.move_to(rx,ry);g.line_to(rx+2400*math.cos(a),ry+2400*math.sin(a));ink(.17 if k%4 else .30);g.set_line_width(.9);g.stroke()
s.flush();L=np.ndarray((H,W,4),np.uint8,s.get_data()).copy();L[m==1]=0
def over(im,L):
    a=L[...,3:]/255.;return np.clip(im*(1-a)+L[...,:3],0,255).astype(np.uint8)
im=over(im,L);g.set_operator(cr.OPERATOR_CLEAR);g.paint();g.set_operator(cr.OPERATOR_OVER)
# coast hatching: short level strokes seaward
g.save()
for yy in range(4,H,5):
    row=m[yy];e=np.flatnonzero(np.diff(row.astype(np.int8)))
    for q in e:
        q=int(q);dr=-1 if row[q+1] else 1;l=random.uniform(9,24);g.move_to(q,yy);g.line_to(q+dr*l,yy);ink(.42);g.set_line_width(1.1);g.stroke()
g.restore();s.flush();A=np.ndarray((H,W,4),np.uint8,s.get_data());A[m==1]=0;s.mark_dirty()
cs,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
for c in cs:
    if len(c)<40:continue
    c=c[:,0].astype(float);k=5;P=np.stack([np.convolve(np.r_[c[-k:,i],c[:,i],c[:k,i]],np.ones(2*k+1)/(2*k+1),'valid') for i in(0,1)],1)[::3]
    g.move_to(*P[0])
    for p in P[1:]:g.line_to(*p)
    g.close_path();ink(.92);g.set_line_width(2.6);g.stroke()
# rivers follow the slope
gy,gx=np.gradient(cv2.GaussianBlur(land,(0,0),6))
for _ in range(26):
    px,py=random.uniform(100,W-100),random.uniform(80,H-80)
    if land[int(py),int(px)]<.55:continue
    pts=[(px,py)];vx=vy=0
    for i in range(420):
        X,Y=int(px),int(py)
        if not(2<X<W-2 and 2<Y<H-2) or land[Y,X]<=0:break
        a,b=-gx[Y,X],-gy[Y,X];n=math.hypot(a,b)+1e-6;vx=vx*.8+a/n*.6+random.gauss(0,.18);vy=vy*.8+b/n*.6+random.gauss(0,.18);n=math.hypot(vx,vy)+1e-6;px+=vx/n*2.2;py+=vy/n*2.2;pts.append((px,py))
    for i in range(1,len(pts)):g.move_to(*pts[i-1]);g.line_to(*pts[i]);ink(.6);g.set_line_width(.6+1.8*i/len(pts));g.stroke()
# mountains along ridges, trees in the lowlands
rid=fbm(44,2.0);C=[]
for _ in range(9000):
    px,py=random.uniform(30,W-30),random.uniform(40,H-20);X,Y=int(px),int(py)
    if d_in[Y,X]<26:continue
    if abs(rid[Y,X])<.16 and land[Y,X]>.3:k='m';r=30
    elif rid[Y,X]>.75:k='t';r=15
    elif random.random()<.012:k='c';r=60
    else:continue
    if all((px-a)**2+((py-b)*1.5)**2>(max(r,q))**2 for a,b,q,_ in C):C.append((px,py,r,k))
for px,py,r,k in sorted(C,key=lambda q:q[1]):
    if k=='m':
        w=random.uniform(17,30);h=w*random.uniform(1.0,1.45);j=lambda:random.uniform(-1.6,1.6);top=(px+j()*2,py-h)
        g.move_to(px-w,py);g.curve_to(px-w*.6,py-h*.35,px-w*.3,py-h*.8,*top);g.curve_to(px+w*.25,py-h*.7,px+w*.6,py-h*.3,px+w,py);g.set_source_rgba(.66,.50,.33,.95);g.fill_preserve();ink(.9);g.set_line_width(1.7);g.stroke()
        for i in range(7):
            q=i/7;sx=top[0]+w*.10+q*w*.75;sy=py-h*(1-q)*.93;g.move_to(sx,sy);g.line_to(sx-w*.16-j(),min(py,sy+h*(.20+.34*(1-q))));ink(.55);g.set_line_width(1.2);g.stroke()
    elif k=='t':
        g.arc(px,py-7,5.2,0,7);g.set_source_rgba(.42,.36,.20,.75);g.fill_preserve();ink(.75);g.set_line_width(1.1);g.stroke();g.move_to(px,py-2);g.line_to(px,py+3);g.stroke()
    else:
        for a in(-9,0,8):
            hh=random.uniform(9,16);g.rectangle(px+a-4,py-hh,8,hh);g.set_source_rgba(.62,.22,.14,.85);g.fill_preserve();ink(.95);g.set_line_width(1.2);g.stroke();g.move_to(px+a-5.5,py-hh);g.line_to(px+a,py-hh-8);g.line_to(px+a+5.5,py-hh);g.close_path();g.set_source_rgba(.45,.12,.08,.95);g.fill_preserve();ink(.95);g.stroke()
# compass roses
for (rx,ry),R in zip(roses,(120,46,58)):
    for r,w in((R,2),(R*.93,.9),(R*.60,1.2)):g.arc(rx,ry,r,0,7);ink(.8);g.set_line_width(w);g.stroke()
    for ring,(n,off,l,b) in enumerate(((8,math.pi/8,.62,.10),(4,math.pi/4,.78,.13),(4,0,1.12,.16))):
        for i in range(n):
            a=off+i*math.tau/n;tip=(rx+R*l*math.cos(a),ry+R*l*math.sin(a))
            for sd in(-1,1):
                q=a+sd*math.pi/4;g.move_to(rx,ry);g.line_to(rx+R*b*1.4*math.cos(q),ry+R*b*1.4*math.sin(q));g.line_to(*tip);g.close_path();g.set_source_rgba(*((.20,.10,.05,.95) if sd>0 else (.80,.62,.40,.95)));g.fill_preserve();ink(.9);g.set_line_width(1);g.stroke()
# a frame of degrees
g.rectangle(26,26,W-52,H-52);ink(.8);g.set_line_width(3);g.stroke();g.rectangle(42,42,W-84,H-84);g.set_line_width(1.2);g.stroke()
for i in range(0,W-84,42):
    if i//42%2:
        for Y in(28,H-41):g.rectangle(42+i,Y,42,13);ink(.72);g.fill()
for i in range(0,H-84,42):
    if i//42%2:
        for X in(28,W-41):g.rectangle(X,42+i,13,42);ink(.72);g.fill()
s.flush();L=np.ndarray((H,W,4),np.uint8,s.get_data()).copy()
wear=np.clip(1.02-.16*np.clip(st2,0,3),.35,1);L=(L*wear[...,None]).astype(np.uint8);im=over(im,L)
cv2.imwrite('OUTDIR/map_tex.png',im)
