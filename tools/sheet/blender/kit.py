import bpy,bmesh,math,random,sys,os
from mathutils import Vector,noise
import addon_utils
addon_utils.enable('cycles',default_set=True)
OUT='OUTDIR/out/';os.makedirs(OUT,exist_ok=True)
def reset(w,h,scale,samples=96,exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable('cycles',default_set=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True
    try:s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception as e:s.cycles.use_denoising=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='Standard';s.view_settings.exposure=exposure;s.render.threads_mode='AUTO'
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=scale;o=bpy.data.objects.new('c',c);o.location=(0,0,10);s.collection.objects.link(o);s.camera=o
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;return s
def world(top,bot,k=1):
    # a soft studio: bright strip above, darker below, so bevels catch a highlight and a shade
    t=bpy.context.scene.world.node_tree;t.nodes.clear();N=t.nodes.new;o=N('ShaderNodeOutputWorld');b=N('ShaderNodeBackground');r=N('ShaderNodeValToRGB');g=N('ShaderNodeSeparateXYZ');c=N('ShaderNodeTexCoord');m=N('ShaderNodeMapRange');m.inputs[1].default_value=-1;m.inputs[2].default_value=1
    L=t.links.new;L(c.outputs['Generated'],g.inputs[0]);L(g.outputs[1],m.inputs[0]);L(m.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs[0]);L(b.outputs[0],o.inputs[0]);b.inputs[1].default_value=k;e=r.color_ramp.elements;e[0].color=(*bot,1);e[1].color=(*top,1);return r
def light(loc,energy,size,col=(1,1,1),rot=None):
    l=bpy.data.lights.new('l','AREA');l.energy=energy;l.size=size;l.color=col;o=bpy.data.objects.new('l',l);o.location=loc;bpy.context.scene.collection.objects.link(o);d=Vector((0,0,0))-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();return o
def mat(name,col,rough=.4,metal=0,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def noise_bump(m,scale,strength,dist=.02,col=None,detail=6):
    t=m.node_tree;b=t.nodes['Principled BSDF'];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs[0]);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=strength;u.inputs['Distance'].default_value=dist;t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    if col:
        r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.3;e[1].position=.72;e[0].color=(*col[0],1);e[1].color=(*col[1],1);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
    return n
def curve(pts,bevel,material,closed=True,z=0,res=8,extrude=0):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=bevel;c.bevel_resolution=res;c.extrude=extrude;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(q[0],q[1],z,1)
    s.use_cyclic_u=closed;o=bpy.data.objects.new('c',c);o.data.materials.append(material);bpy.context.scene.collection.objects.link(o);return o
def rrect(w,h,r,n=12):
    P=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):t=math.radians(a+90*i/n);P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return P
def slab(pts,depth,bevel,material,z=0,seg=4):
    me=bpy.data.meshes.new('s');bm=bmesh.new();vs=[bm.verts.new((x,y,0)) for x,y in pts];f=bm.faces.new(vs);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,depth),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new('s',me);o.location.z=z;o.data.materials.append(material);bpy.context.scene.collection.objects.link(o)
    if bevel:b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(40);b.harden_normals=False
    return o
def render(name):
    bpy.context.scene.render.filepath=OUT+name+'.png';bpy.ops.render.render(write_still=True);print('rendered',name,flush=True)
