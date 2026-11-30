import bpy, bmesh, math, os, sys
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- perfil (r,z) con radio de redondeo por esquina
P=[((0,0.14),0),((0.50,0.14),.03),((0.50,-0.22),.03),((0.68,-0.22),.04),((0.68,0),.03),
   ((1,0),.42),((1,1.70),.42),((0.52,1.70),.03),((0.52,2.03),.05),((0.33,2.03),.04),((0.33,1.80),.03),((0,1.80),0)]
def perfil():
    out=[]
    for i,(p,r) in enumerate(P):
        p=Vector(p)
        if r==0: out.append(p); continue
        a=(Vector(P[i-1][0])-p).normalized(); b=(Vector(P[i+1][0])-p).normalized()
        t1=p+a*r; t2=p+b*r; c=p+(a+b)*r
        a1=math.atan2(*(t1-c).yx); a2=math.atan2(*(t2-c).yx)
        d=(a2-a1+math.pi)%(2*math.pi)-math.pi
        n=14 if r>.2 else 5
        for k in range(n+1):
            ang=a1+d*k/n; out.append(c+Vector((math.cos(ang),math.sin(ang)))*r)
    return out
prof=perfil(); N=160
TH=math.radians(80); Z0,Z1=0.15,1.55
bm=bmesh.new(); uv=bm.loops.layers.uv.new("UV")
rings=[[bm.verts.new((p.x*math.sin(t),-p.x*math.cos(t),p.y)) for t in [(-math.pi+2*math.pi*j/N) for j in range(N)]] for p in prof]
for i in range(len(prof)-1):
    for j in range(N):
        j2=(j+1)%N
        vs=[rings[i][j],rings[i][j2],rings[i+1][j2],rings[i+1][j]]
        f=bm.faces.new(vs)
        ths=[-math.pi+2*math.pi*j/N,-math.pi+2*math.pi*(j+1)/N]
        for l,(ti,pi_) in zip(f.loops,[(0,i),(1,i),(1,i+1),(0,i+1)]):
            l[uv].uv=(ths[ti]/(2*TH)+.5,(prof[pi_].y-Z0)/(Z1-Z0))
        f.smooth=True
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,-0.9))
me=bpy.data.meshes.new("Cabeza"); bm.to_mesh(me); bm.free()

def material(cara):
    m=bpy.data.materials.new("Plastico_"+cara); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tex=nt.nodes.new("ShaderNodeTexImage"); tex.image=bpy.data.images.load(f"{D}/caras/{cara}.png"); tex.extension='CLIP'
    mix=nt.nodes.new("ShaderNodeMix"); mix.data_type='RGBA'
    mix.inputs[6].default_value=(1.0,0.60,0.0,1)
    nt.links.new(tex.outputs["Alpha"],mix.inputs[0]); nt.links.new(tex.outputs["Color"],mix.inputs[7])
    nt.links.new(mix.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.16
    for k,v in (("Coat Weight",0.6),("Coat Roughness",0.05),("Subsurface Weight",0.08),("IOR",1.5)):
        if k in b.inputs: b.inputs[k].default_value=v
    return m
def cabeza(cara,loc=(0,0,0),rot=(0,0,0),s=1):
    o=bpy.data.objects.new("Cabeza_"+cara,me.copy()); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material(cara)); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; o.scale=(s,s,s)
    return o

sc=bpy.context.scene; sc.render.engine='CYCLES'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
    for d in pr.devices: d.use=True
    sc.cycles.device='GPU'
except Exception as e: print("CPU",e)
sc.cycles.samples=64; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0,0,0,1)
def luz(n,loc,size,pot,col=(1,1,1)):
    l=bpy.data.lights.new(n,'AREA'); l.size=size; l.energy=pot; l.color=col
    o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
luz("Principal",(-3.5,-4.5,4.2),4,520); luz("Relleno",(4.5,-3,0.6),5,140); luz("Contra",(2.5,5,3),3,260)
cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.lens=85; cam.location=(0,-9.5,0.05); cam.rotation_euler=(math.radians(90),0,0)

os.makedirs(f"{D}/renders",exist_ok=True)
caras=["feliz","risa","pensando","guino"]
h=cabeza("feliz",rot=(-8,6,18))
sc.render.resolution_x=sc.render.resolution_y=1024; sc.render.film_transparent=True
solo=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
for c in caras:
    if solo and c not in solo: continue
    h.data.materials[0]=material(c)
    sc.render.filepath=f"{D}/renders/avatar_{c}.png"; bpy.ops.render.render(write_still=True)
h.data.materials[0]=material("risa"); h.location=(-1.15,0,0.55); h.rotation_euler=[math.radians(a) for a in (-6,-14,14)]
cabeza("feliz",loc=(1.2,0.3,-0.55),rot=(-10,20,-16))
if not solo or "duo" in solo:
    sc.render.film_transparent=False; sc.render.resolution_x=sc.render.resolution_y=1440; cam.location=(0,-13,0.1)
    sc.render.filepath=f"{D}/renders/duo.png"; bpy.ops.render.render(write_still=True)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{D}/cabeza_lego.blend")
try:
    bpy.ops.export_scene.gltf(filepath=f"{D}/cabeza_lego.glb",export_format='GLB')
except Exception as e: print("GLB fallo:",e)
