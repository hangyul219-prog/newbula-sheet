exec(open('OUTDIR/kit.py').read())
import numpy as np
which=sys.argv[1:]
def chrome(k=1,warm=0):
    r=world((1,1,1),(.02,.03,.08),k).color_ramp;e=r.elements
    for p,c in((.30,(.10,.13,.26)),(.47,(.55,.62,.80)),(.52,(.04,.05,.12)),(.62,(.34,.40,.58)),(.80,(1,1,1))):
        x=r.elements.new(p);x.color=(*c,1)
# ---------------- FF
def ff(name,tone,inner):
    reset(480,480,2,160);chrome(1.15);light((-3,3.6,5),200,1.4);light((3.2,-2.4,3),40,1.2,(.5,.65,1))
    si=mat('si',tone,.16,1);dk=mat('dk',(.012,.02,.07),.45,.2);gm=mat('in',inner,.2,1)
    curve(rrect(2-.052,2-.052,.115),.026,si);curve(rrect(2-.108,2-.108,.092),.013,dk,z=.004);curve(rrect(2-.142,2-.142,.078),.0125,gm,z=.012);curve(rrect(2-.168,2-.168,.066),.006,dk,z=.0)
    for x in(-1,1):
        for y in(-1,1):   # a small mitred mount on every corner
            P=[(.0,.0),(.205,.0),(.178,.036),(.086,.050),(.050,.086),(.036,.178),(.0,.205)];P=[(x*(1-.016-a),y*(1-.016-b)) for a,b in P]
            slab(P if x*y>0 else P[::-1],.05,.012,si,z=.0,seg=3)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=.024,location=(x*(1-.062),y*(1-.062),.055));o=bpy.context.object;o.data.materials.append(gm);bpy.ops.object.shade_smooth()
    render(name)
if 'ff' in which:ff('ff_win',(.88,.90,.96),(.75,.80,.92));ff('ff_on',(1.0,.84,.50),(1.0,.78,.36))
if 'ffbtn' in which:
    for n,c,rim in(('ff_btn',(.028,.05,.30),(.80,.83,.92)),('ff_btn_on',(.09,.20,.72),(1.0,.86,.52))):
        reset(480,120,4,128);chrome(1.0);light((-2,3,5),180,2);m=mat('e',c,.18,.0,Coat_Weight=1.0,Coat_Roughness=.06);si=mat('si',rim,.18,1)
        slab(rrect(3.80,.80,.16),.10,.07,m,seg=8);curve(rrect(3.86,.86,.19),.036,si,z=.05);render(n)
# ---------------- Octopath: iron strips with a pale rim
def hexs(w,h,t,left=True):return [(-w/2+(t if left else 0),h/2),(-w/2,0),(-w/2+(t if left else 0),-h/2),(w/2-t,-h/2),(w/2,0),(w/2-t,h/2)] if left else [(-w/2,h/2),(-w/2,-h/2),(w/2-t,-h/2),(w/2,0),(w/2-t,h/2)]
if 'octo' in which:
    for n,left,base,rim,coat in(('oc_strip',False,((.010,.010,.013),(.045,.043,.050)),(.62,.58,.50),.25),('oc_strip_on',False,((.03,.035,.20),(.10,.13,.55)),(1,.95,.82),1),('oc_btn',True,((.018,.018,.022),(.07,.068,.075)),(.70,.66,.58),.3),('oc_btn_on',True,((.03,.05,.26),(.09,.20,.66)),(1,.95,.82),1),('oc_title',False,((.05,.008,.010),(.20,.030,.035)),(.86,.70,.40),.5)):
        reset(960,128,7.5,128);world((.9,.88,.84),(.02,.02,.03),.9);light((-2.5,2.6,4),170,2,(1,.96,.88));light((3,-2,3),30,2,(.5,.6,1))
        m=mat('iron',base[0],.38,.55,Coat_Weight=coat,Coat_Roughness=.12);noise_bump(m,5.5,.30,.018,base);g=mat('rim',rim,.24,1);P=hexs(7.30,.86,.30,left)
        slab(P,.10,.045,m,seg=4);Q=hexs(7.34,.90,.31,left);curve(Q if left else Q,.016,g,z=.055)
        I=hexs(7.02,.66,.235,left);curve(I,.0055,g,z=.104);render(n)
# ---------------- Metaphor: torn paper, thick paint, a chalk ring
def fbm(x,y,o=5):
    v=0;a=.5;f=1
    for i in range(o):v+=a*noise.noise(Vector((x*f,y*f,i*7.3)));a*=.5;f*=2
    return v
def field(nx,ny,w,h,fn,material,name=None,keep=.0):
    V=[];F=[];Z={};me=bpy.data.meshes.new('f')
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*w;y=(j/ny-.5)*h;z=fn(x,y);Z[i,j]=z;V.append((x,y,max(z,0)))
    for j in range(ny):
        for i in range(nx):
            if min(Z[i,j],Z[i+1,j],Z[i+1,j+1],Z[i,j+1])>keep:a=j*(nx+1)+i;F.append((a,a+1,a+nx+2,a+nx+1))
    me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new('f',me);o.data.materials.append(material);bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return o
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
def paint(name,w,h,px,col,seed,dry=.75,rough=.62):
    reset(px,int(px*h/w),w,128);world((1,1,1),(.10,.12,.14),.75);light((-w*.3,3.2,3.2),190,3.2);light((w*.4,-2,2.5),40,1.5,(.6,.8,1))
    m=mat('paint',col,rough,0,Coat_Weight=.10,Coat_Roughness=.45)
    def f(x,y):
        u=x/w+.5;v=y/h*2;s=seed
        edge=.80+.20*fbm(u*2.4+s,3.1)+.10*fbm(u*11+s,9.2);side=.80+.20*fbm(u*2.4+s,23.1)+.10*fbm(u*11+s,29.2)
        lim=edge if v>0 else side;a=1-sm(lim-.10,lim+.03,abs(v))
        br=.5+.5*fbm(u*2.0+s,v*9+s)*1.6;fine=fbm(u*5+s,v*34+s,3)
        end=dry*(max(0,u-.52)/.48)**1.7;a*=sm(end-.16,end+.10,br*.75+.25+fine*.35) if u>.5 else 1
        start=.03+.05*fbm(v*3+s,1.7)+.03*fbm(v*14+s,4.4);a*=sm(start,start+.018,u)
        if a<.42:return -1
        return .015+.10*a*(.55+.55*br)+.045*fine*.7+.03*fbm(x*1.3+s,y*7,3)
    field(int(px*.62),int(px*.62*h/w),w,h,f,m);render(name)
def paper(name,w,h,px,seed,col=(.90,.885,.84),tear=.055,curl=.02):
    reset(px,int(px*h/w),w+.24,128);bpy.context.scene.render.resolution_y=int(px*(h+.24)/(w+.24));world((1,1,1),(.55,.58,.62),.62);light((-w*.35,h*1.1+2,3.4),120,1.8,(1,.97,.92))
    m=mat('paper',col,.92,0);noise_bump(m,34,.25,.010,((col[0]*.90,col[1]*.89,col[2]*.86),col))
    fib=mat('fibre',(.97,.96,.93),.95,0);noise_bump(fib,70,.6,.01)
    def ed(t,k,s):return tear*(.6+1.5*fbm(t*2.6+s,k*11.1+s)+.8*fbm(t*13+s,k*5.7+s,4))
    def inside(x,y,g):
        return min(w/2-x-ed(y,1,seed)-g,w/2+x-ed(y,2,seed)-g,h/2-y-ed(x,3,seed)-g,h/2+y-ed(x,4,seed)-g)
    lift=lambda x,y:curl*(fbm(x*.7+seed,y*.9)+.6)
    nx=int(px*.55);ny=int(px*.55*h/w)
    field(nx,ny,w,h,lambda x,y:(.02+lift(x,y) if inside(x,y,.0)>0 else -1),fib)
    field(nx,ny,w,h,lambda x,y:(.034+lift(x,y)+.004*fbm(x*9,y*9,3) if inside(x,y,.028+.022*fbm(x*5+seed,y*5))>0 else -1),m)
    # soft contact shadow on an invisible table
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.012));bpy.context.object.is_shadow_catcher=True;render(name)
if 'paint' in which or 'meta' in which:
    paint('mt_red',9,1.5,1200,(.52,.006,.018),3.7);paint('mt_teal',9,1.5,1200,(.006,.20,.19),11.3)
if 'meta' in which:
    paper('mt_label',6,.62,1100,2.2);paper('mt_card',5,2.6,1000,8.8,tear=.05);paper('mt_dark',6,.62,1100,5.1,col=(.030,.036,.040))
if 'ring' in which:
    reset(1100,1100,10,96);world((1,1,1),(.5,.5,.5),.9);light((-3,4,6),200,3);m=mat('chalk',(.93,.92,.88),.85,0)
    def f(x,y):
        r=math.hypot(x,y);a=math.atan2(y,x);n=fbm(math.cos(a)*2.2+4,math.sin(a)*2.2+4);k=fbm(x*3.1,y*3.1,5)
        for R,w,d in((4.45,.105+.09*n,.30),(4.05,.018,.10),(3.86,.010,.16)):
            if abs(r-R-.05*n)<w and k>-d-.12*(1-abs(math.sin(a*1.5+.6))):return .03+.02*k
        t=(a/math.tau*72)%1
        if 4.11<r<(4.30 if int(a/math.tau*72)%6==0 else 4.19) and abs(t-.5)<.035/(r*.09):return .03
        return -1
    field(900,900,10,10,f,m);render('mt_ring')
