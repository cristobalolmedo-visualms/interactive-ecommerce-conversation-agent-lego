"""Modela en Blender las piezas que Leo se pone en la cabeza y las exporta juntas a accesorios.glb.

Uso: /Applications/Blender.app/Contents/MacOS/Blender -b -P accesorios.py
Medidas en las mismas unidades que la cabeza de la página: cuerpo de radio 1, de z=-0.9 a z=0.8,
taco de radio 0.52 hasta z=1.13. En Blender el frente es -Y; al exportar pasa a +Z, como en la página.
"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

D = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
N = 72


def material(nombre, color, rugosidad=0.25, barniz=1.0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rugosidad
    p.inputs["Coat Weight"].default_value = barniz
    p.inputs["Coat Roughness"].default_value = 0.06
    return m


def torno(perfil, cerrar=True):
    """Gira un perfil [(r, z), …] alrededor del eje Z. Con cerrar=True une el último punto con el primero."""
    bm = bmesh.new()
    aros = [[bm.verts.new((r * math.sin(t), -r * math.cos(t), z)) for t in (2 * math.pi * j / N for j in range(N))] for r, z in perfil]
    for i in range(len(perfil) - (0 if cerrar else 1)):
        a, b = aros[i], aros[(i + 1) % len(perfil)]
        for j in range(N):
            j2 = (j + 1) % N
            try: bm.faces.new([a[j], a[j2], b[j2], b[j]])
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cupula(R, z0, z1, h, n=18):
    """Perfil de fuera: pared recta de z0 a z1 y casquete elíptico de altura h."""
    return [(R, z0)] + [(R * math.cos(a), z1 + h * math.sin(a)) for a in (math.pi / 2 * k / n for k in range(n + 1))]


def cascara(R, z0, z1, h, grosor=0.07):
    fuera = cupula(R, z0, z1, h); dentro = cupula(R - grosor, z0, z1, h - grosor)
    return torno(fuera + dentro[::-1])


def objeto(nombre, bm, mat, padre=None):
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    if padre: o.parent = padre
    return o


def aplica(o, mod):
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.scene.objects: x.select_set(x is o)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def resta(o, cortador):
    """Quita del objeto el volumen del cortador y borra el cortador."""
    m = o.modifiers.new("corte", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = cortador
    aplica(o, m); bpy.data.objects.remove(cortador)
    for p in o.data.polygons: p.use_smooth = True


def aristas(o, grados=38):
    m = o.modifiers.new("aristas", "EDGE_SPLIT"); m.split_angle = math.radians(grados); aplica(o, m)


def caja(centro, medios, giro_y=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(centro) @ Matrix.Rotation(giro_y, 4, "Y") @ Matrix.Diagonal((*medios, 1)))
    return objeto("cortador", bm, GRIS)


def cilindro_y(centro, rx, rz, largo):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=1, radius2=1, depth=largo)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(centro) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((rx, rz, 1, 1)))
    return objeto("cortador", bm, GRIS)


def esfera(centro, radios):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(centro) @ Matrix.Diagonal((*radios, 1)))
    return bm


GRIS = material("gris", (0.5, 0.5, 0.5))
NARANJA = material("naranja", (0.90, 0.30, 0.02))
CASTANO = material("castano", (0.13, 0.06, 0.025))
AZUL = material("azul", (0.0, 0.16, 0.55))
CUERO = material("cuero", (0.33, 0.17, 0.07), 0.35)
CINTA = material("cinta", (0.06, 0.03, 0.015), 0.35)
VERDE = material("verde", (0.0, 0.42, 0.13))
ROJO = material("rojo", (0.72, 0.02, 0.02))
BLANCO = material("blanco", (0.95, 0.95, 0.93), 0.85, 0.0)

def prisma_y(a, b, zc, n=4.0, y0=-2.0, y1=0.0, pasos=72):
    """Cortador: rectángulo de esquinas redondas (superelipse de semiejes a y b) extruido a lo largo de Y."""
    bm = bmesh.new(); f, t = [], []
    for k in range(pasos):
        ang = 2 * math.pi * k / pasos; c, s_ = math.cos(ang), math.sin(ang)
        x = a * math.copysign(abs(c) ** (2 / n), c); z = zc + b * math.copysign(abs(s_) ** (2 / n), s_)
        f.append(bm.verts.new((x, y0, z))); t.append(bm.verts.new((x, y1, z)))
    for k in range(pasos):
        k2 = (k + 1) % pasos; bm.faces.new([f[k], f[k2], t[k2], t[k]])
    bm.faces.new(f[::-1]); bm.faces.new(t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto("cortador", bm, GRIS)


# ---- Casco de obra: cúpula, ala con visera y nervio central
casco = objeto("casco", cascara(1.10, 0.30, 0.55, 0.72), NARANJA)
bm = torno([(1.04, 0.30), (1.30, 0.27), (1.33, 0.31), (1.30, 0.35), (1.04, 0.38)])
for v in bm.verts:
    if v.co.y < 0: v.co.y *= 1.20          # la visera sobresale por delante
objeto("casco_ala", bm, NARANJA, casco)
bm = esfera((0, 0, 0.55), (0.14, 1.125, 0.775))
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.5), plane_no=(0, 0, 1), clear_inner=True)
objeto("casco_nervio", bm, NARANJA, casco)

# ---- Pelo: casquete con flequillo ladeado y patillas
# (volumen alto, flequillo peinado hacia un lado, patillas cortas y un mechón rebelde atrás)
bm = cascara(1.10, -0.12, 0.40, 0.90)
for v in bm.verts:
    if v.co.z > 0.4: v.co.x += 0.07 * min(1.0, (v.co.z - 0.4) / 0.6)        # el volumen cae hacia un lado
pelo = objeto("pelo", bm, CASTANO)
resta(pelo, caja((0, -1.0, -0.20), (0.83, 1.0, 0.68), math.radians(13)))
bm = esfera((0, 0, 0), (0.30, 0.20, 0.13))
bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((0.55, 0.50, 1.12)) @ Matrix.Rotation(math.radians(-35), 4, "Y") @ Matrix.Rotation(math.radians(25), 4, "Z"))
objeto("pelo_mechon", bm, CASTANO, pelo)
bm = esfera((0, 0, 0), (0.62, 0.50, 0.16))
bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((-0.22, -0.66, 0.78)) @ Matrix.Rotation(math.radians(14), 4, "Y") @ Matrix.Rotation(math.radians(-24), 4, "X"))
objeto("pelo_tupe", bm, CASTANO, pelo)

# ---- Casco de astronauta clásico, con la correa de la barbilla rajada
astro = objeto("astronauta", cascara(1.13, -0.86, 0.45, 0.85, 0.08), AZUL)
resta(astro, cilindro_y((0, -1.0, 0.0), 0.94, 0.66, 2.0))
resta(astro, caja((0.26, -1.0, -0.76), (0.04, 0.6, 0.22), math.radians(24)))

# ---- Sombrero vaquero: copa con pliegue central, ala levantada a los lados y cinta
bm = torno([(0, 0.45), (0.98, 0.45), (0.90, 1.22), (0.78, 1.38), (0.40, 1.36), (0, 1.34)], cerrar=False)
for v in bm.verts:
    if v.co.z > 1.0:
        v.co.z -= 0.13 * math.exp(-(v.co.x / 0.34) ** 2) * min(1.0, (v.co.z - 1.0) / 0.3)     # pliegue de delante atrás
vaquero = objeto("vaquero", bm, CUERO)
bm = torno([(0.90, 0.45), (1.82, 0.45), (1.86, 0.49), (1.82, 0.53), (0.90, 0.53)])
for v in bm.verts:
    v.co.z += 0.45 * (abs(v.co.x) / 1.86) ** 2.4
    v.co.y *= 1.08
objeto("vaquero_ala", bm, CUERO, vaquero)
objeto("vaquero_cinta", torno([(0.965, 0.53), (0.995, 0.53), (0.975, 0.74), (0.945, 0.74)]), CINTA, vaquero)

# ---- Gorra: casquete alto sobre la frente, visera larga algo caída y botón
gorra = objeto("gorra", cascara(1.09, 0.55, 0.62, 0.64), VERDE)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=0.92, radius2=0.92, depth=0.09)
bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((0, -0.15, 0.60)) @ Matrix.Rotation(math.radians(8), 4, "X") @ Matrix.Translation((0, -0.62, 0)))
objeto("gorra_visera", bm, VERDE, gorra)
objeto("gorra_boton", esfera((0, 0, 1.26), (0.10, 0.10, 0.05)), VERDE, gorra)


# ---- Gorro de Navidad: cono caído hacia un lado, borde de pelo y pompón
def caida(x, z):
    s = max(0.0, z - 0.9)
    return x + 0.30 * s * s, z - 0.11 * s * s


bm = torno([(0, 0.45), (1.06, 0.45), (1.0, 0.75), (0.78, 1.15), (0.50, 1.6), (0.22, 2.05), (0.0, 2.3)], cerrar=False)
for v in bm.verts: v.co.x, v.co.z = caida(v.co.x, v.co.z)
navidad = objeto("navidad", bm, ROJO)
objeto("navidad_borde", torno([(1.10 + 0.18 * math.cos(a), 0.50 + 0.18 * math.sin(a)) for a in (2 * math.pi * k / 20 for k in range(20))]), BLANCO, navidad)
px, pz = caida(0, 2.3)
objeto("navidad_pompon", esfera((px, 0, pz), (0.22, 0.22, 0.22)), BLANCO, navidad)

for o in list(bpy.context.scene.objects): aristas(o)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(D, "accesorios.glb"), export_format="GLB", export_apply=True, export_yup=True)
print("PIEZAS", sorted(o.name for o in bpy.context.scene.objects if not o.parent))
