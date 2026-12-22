exec(open('OUTDIR/kit.py').read())
s=reset(1920,1080,16,48);s.render.film_transparent=False;world((.30,.34,.46),(.06,.05,.05),.55)
light((9.2,5.6,3.6),1500,2.0,(1,.80,.56));light((-7,-4,5),150,5,(.50,.58,1))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=640,y_subdivisions=360,size=1);o=bpy.context.object;o.scale=(16.6,9.34,1);bpy.ops.object.transform_apply(scale=True)
rn=random.Random(3);cr=[(rn.uniform(-8,8),rn.uniform(-4.5,4.5),rn.uniform(0,math.pi),rn.uniform(.012,.035),rn.uniform(1.5,5)) for _ in range(34)]
for v in o.data.vertices:
    x,y,_=v.co;z=.10*noise.noise(Vector((x*.35,y*.35,2)))
    for f in(-4.15,0,4.15):z+=(.085 if f else -.07)*math.exp(-abs(x-f)*7)
    z+=.075*math.exp(-abs(y+.1)*7)
    for a,b,t,k,L in cr:
        dx,dy=x-a,y-b;p=dx*math.cos(t)+dy*math.sin(t);q=abs(-dx*math.sin(t)+dy*math.cos(t))
        if abs(p)<L:z+=k*math.exp(-q*6)*(1-(p/L)**2)
    v.co.z=z+.010*noise.noise(Vector((x*5,y*5,4)))
for p in o.data.polygons:p.use_smooth=True
m=mat('map',(1,1,1),.82,0);t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('OUTDIR/map_tex.png');t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);o.data.materials.append(m)
g=t.nodes.new('ShaderNodeTexNoise');g.inputs['Scale'].default_value=26;g.inputs['Detail'].default_value=8;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],g.inputs[0]);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.35;u.inputs['Distance'].default_value=.02;t.links.new(g.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
render('oc_map')
