"""Rebuild Lantern machine from the newly supplied white gashapon reference."""
import bpy, math, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND_OUT = os.path.join(ROOT, "blender", "Lantern-Reference.blend")
GLB_OUT = os.path.join(ROOT, "public", "models", "concepts", "02-sakura-lantern.glb")
PREVIEW_OUT = os.path.join(ROOT, "design", "lantern-reference-preview.png")
os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)
os.makedirs(os.path.dirname(PREVIEW_OUT), exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 640, 800
scene.view_settings.view_transform = "AgX"
scene.world.color = (.12, .12, .12)

model = bpy.data.collections.new("02 Lantern Reference | Editable Model")
scene.collection.children.link(model)
groups = {}
for name in ("Main Housing", "Upper Display", "Controls", "Prize Outlet", "Labels"):
    c = bpy.data.collections.new(name)
    model.children.link(c)
    groups[name] = c

def material(name, color, rough=.32, metal=0, alpha=1):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Alpha"].default_value = alpha
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = .25
        p.inputs["Coat Roughness"].default_value = .2
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        p.inputs["Transmission Weight"].default_value = .42
        p.inputs["IOR"].default_value = 1.45
    return m

white = material("Housing | soft white ABS", (.83, .86, .92), .25, .02)
white_hi = material("Housing | clean white trim", (.97, .98, 1), .22, .03)
gray = material("Housing | recessed cool gray", (.43, .49, .58), .39, .08)
blue = material("Control | cobalt blue", (.025, .18, .64), .23, .22)
blue_hi = material("Control | blue dial glass", (.08, .44, .92), .18, .2)
metal = material("Control | satin aluminum", (.67, .74, .83), .22, .72)
dark = material("Outlet | deep shadow", (.025, .034, .055), .42, .05)
coral = material("Display | coral", (.94, .18, .21), .28, .03)
yellow = material("Display | yellow", (1, .76, .08), .25, .02)
mint = material("Display | mint", (.05, .68, .63), .24, .02)
glass = material("Display | transparent curved cover", (.57, .78, .92), .09, .05, .23)
glass.node_tree.nodes.get("Principled BSDF").inputs["Transmission Weight"].default_value = .62
capsule = material("Display | pearl capsule", (.97, .9, .72), .2, .08)

def move(obj, group, name, mat=None, bevel=0):
    for c in tuple(obj.users_collection): c.objects.unlink(obj)
    groups[group].objects.link(obj)
    obj.name = name
    if mat: obj.data.materials.append(mat)
    if obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    if bevel:
        b = obj.modifiers.new("Molded corner radius", "BEVEL")
        b.width, b.segments = bevel, 4
    return obj

def box(name, loc, dims, mat, group="Main Housing", bevel=.04, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return move(o, group, name, mat, bevel)

def sphere(name, loc, scale, mat, group="Upper Display", seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.scale=scale
    return move(o, group, name, mat)

def cyl(name, loc, radius, depth, mat, group, rot=(0,0,0), bevel=.012, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    return move(bpy.context.object, group, name, mat, bevel)

def torus(name, loc, major, minor, mat, group, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=major, minor_radius=minor, location=loc, rotation=rot)
    return move(bpy.context.object, group, name, mat)

def text(name, body, loc, size, mat, rot=(math.pi/2,0,0)):
    c=bpy.data.curves.new(name,"FONT"); c.body=body; c.size=size; c.align_x="CENTER"; c.align_y="CENTER"; c.extrude=.001
    o=bpy.data.objects.new(name,c); groups["Labels"].objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(mat); return o

def front_y(z):
    return -.76 + (2.15-z)*.137
face_rot=(math.radians(81),0,0)

# Rectangular cabinet, broad top hood, and the characteristic receding lower face.
box("Lantern | one-piece rectangular cabinet", (0,.18,1.68), (1.82,1.22,3.1), white, bevel=.11)
box("Lantern | right side access panel", (.919,.18,1.7), (.022,1.07,2.55), white_hi, bevel=.035)
box("Lantern | plinth", (0,.02,.16), (1.9,1.48,.28), white_hi, bevel=.09)

# Sloped front panel is an editable solid mesh. Face angles backward toward base like reference.
def sloped_panel():
    verts=[]
    for x in (-.85,.85):
        verts.extend([(x,-.765,2.17),(x,-.505,.20),(x,-.355,.20),(x,-.615,2.17)])
    faces=[(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2),(0,1,2,3),(4,7,6,5)]
    mesh=bpy.data.meshes.new("Sloped control panel mesh"); mesh.from_pydata(verts,[],faces); mesh.update()
    o=bpy.data.objects.new("Lantern | sloped molded control face",mesh); groups["Main Housing"].objects.link(o); mesh.materials.append(white_hi)
    b=o.modifiers.new("Soft panel seams","BEVEL"); b.width=.035; b.segments=3
    return o
sloped_panel()

# Large top hood and fascia, with the front visor projecting over the clear showcase.
box("Lantern | upper display rear housing", (0,.37,2.76), (1.82,.62,.75), white, bevel=.12)
box("Lantern | top canopy", (0,-.005,3.16), (1.97,1.52,.32), white_hi, bevel=.10)
box("Lantern | forward visor", (0,-.62,3.05), (1.91,.45,.12), white_hi, bevel=.055, rot=(math.radians(-5),0,0))
text("Lantern | canopy logo", "13 KINGDOM", (.16,-.855,3.19), .078, blue)
box("Lantern | small pink header mark", (-.73,-.842,3.19), (.22,.02,.095), coral, "Labels", .015, rot=face_rot)

# Curved clear display window and simple product showcase behind it.
box("Lantern | display inner backing", (0,-.20,2.64), (1.53,.08,.89), gray, "Upper Display", .08)
sphere("Lantern | curved clear display dome", (0,-.465,2.64), (.79,.43,.63), glass, "Upper Display", 48, 32)
box("Lantern | left showcase edge", (-.81,-.44,2.65), (.08,.47,.94), white_hi, "Upper Display", .04)
box("Lantern | right showcase edge", (.81,-.44,2.65), (.08,.47,.94), white_hi, "Upper Display", .04)
# Generic collectible card: colored blocks and toy icon, no external character branding.
box("Lantern | display card", (-.34,-.694,2.59), (.63,.035,.54), white_hi, "Upper Display", .035, rot=face_rot)
box("Lantern | display card sky field", (-.34,-.717,2.70), (.58,.018,.28), mint, "Upper Display", .018, rot=face_rot)
box("Lantern | display card title bar", (-.34,-.73,2.47), (.52,.018,.055), coral, "Upper Display", .01, rot=face_rot)
sphere("Lantern | card toy icon", (-.42,-.742,2.70), (.115,.028,.12), yellow, "Upper Display", 24, 16)
sphere("Lantern | card capsule icon", (-.21,-.74,2.61), (.11,.03,.105), coral, "Upper Display", 24, 16)
for x in (-.56,-.43,-.30,-.17):
    sphere("Lantern | card star", (x,-.75,2.40), (.025,.012,.025), blue, "Upper Display", 12, 8)
# Smooth internal scoop where prizes collect.
sphere("Lantern | white prize cradle", (.30,-.45,2.41), (.39,.34,.19), white_hi, "Upper Display")
sphere("Lantern | sample capsule", (.30,-.54,2.48), (.15,.14,.15), capsule, "Upper Display")
torus("Lantern | display lower seam", (0,-.42,2.20), .70, .025, white_hi, "Upper Display", (math.pi/2,0,0))

# Oversized circular blue crank, secondary indicators, coin slot and instruction marks.
cz=1.47; cy=front_y(cz)-.075
torus("Lantern | blue dial outer rim", (0,cy,cz), .345, .054, blue, "Controls", face_rot)
torus("Lantern | dial silver index ring", (0,cy-.008,cz), .265, .017, metal, "Controls", face_rot)
cyl("Lantern | rotary dial face", (0,cy-.018,cz), .238,.105,blue_hi,"Controls",face_rot,.018)
cyl("Lantern | rotary dial hub", (0,cy-.077,cz), .145,.025,blue,"Controls",face_rot,.014)
torus("Lantern | rotary dial inner ring", (0,cy-.093,cz), .19,.012,white_hi,"Controls",face_rot)
# Handle across the face: short silver shaft and rounded knob, rotated with panel.
cyl("Lantern | crank axle", (.115,cy-.14,cz), .032,.23,metal,"Controls",(0,math.pi/2,0),.01,32)
sphere("Lantern | crank grip", (.25,cy-.145,cz), (.075,.065,.075), white_hi,"Controls")
text("Lantern | dial instruction", "TURN", (0,front_y(1.08)-.045,1.08), .07, blue, face_rot)

# Coin entry and two small indicator controls on right of the dial.
for name,z in (("coin slot",1.79),("indicator",1.52),("button",1.24)):
    y=front_y(z)-.05
    if name=="coin slot":
        box("Lantern | coin slot badge", (.57,y,z), (.26,.075,.16), blue, "Controls", .045, face_rot)
        box("Lantern | coin slot", (.57,y-.045,z), (.16,.022,.022), metal, "Controls", .009, face_rot)
    elif name=="indicator":
        cyl("Lantern | status light bezel", (.57,y,z), .075,.045,white_hi,"Controls",face_rot,.01)
        sphere("Lantern | status light", (.57,y-.035,z), (.04,.025,.04), coral,"Controls",20,12)
    else:
        box("Lantern | blue instruction tab", (.57,y,z), (.12,.045,.15), blue,"Controls",.025,face_rot)
        text("Lantern | tab mark", "1", (.57,y-.028,z), .065, white_hi, face_rot)

# Recessed product outlet on slanted lower face and molded catch lip.
oz=.65; oy=front_y(oz)-.065
torus("Lantern | outlet silver ring", (-.43,oy,oz), .205,.035,metal,"Prize Outlet",face_rot)
cyl("Lantern | deep capsule outlet", (-.43,oy-.018,oz), .166,.06,dark,"Prize Outlet",face_rot,.012)
box("Lantern | outlet lower sill", (-.43,oy-.075,.48), (.43,.19,.07), white_hi,"Prize Outlet",.025,face_rot)
box("Lantern | catch tray lip", (0,front_y(.25)-.08,.27), (.98,.12,.12), white_hi,"Prize Outlet",.045,face_rot)

# Minimal product and safety text, aligned with the angled face.
text("Lantern | panel caption", "CAPSULE MACHINE", (.38,front_y(.92)-.038,.92), .052, gray, face_rot)
box("Lantern | notice plaque", (.39,front_y(.72)-.04,.72), (.38,.025,.12), white, "Labels", .012, face_rot)
text("Lantern | notice print", "TAKE ONE", (.39,front_y(.72)-.058,.72), .04, blue, face_rot)

# Product-preview setup excluded from the exported model.
stage=bpy.data.collections.new("Preview Only | Camera and Lights"); scene.collection.children.link(stage)
def stage_obj(o):
    for c in tuple(o.users_collection): c.objects.unlink(o)
    stage.objects.link(o); return o
def aim(o, at): o.rotation_euler=(Vector(at)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,.008)); floor=stage_obj(bpy.context.object); floor.name="Preview floor"; floor.data.materials.append(material("Preview | muted plum gray",(.15,.12,.14),.52))
bpy.ops.object.camera_add(location=(4.6,-8.8,4.2)); cam=stage_obj(bpy.context.object); cam.name="Preview camera"; aim(cam,(0,0,1.76)); cam.data.type="ORTHO"; cam.data.ortho_scale=4.2; scene.camera=cam
for name,loc,power,size,color in (("Key",(2,-4.5,6),900,4,(1,.85,.72)),("Fill",(-3,-3,3.6),700,3.5,(.68,.8,1)),("Rim",(1.5,3.4,4.5),1000,3,(1,.5,.32))):
    bpy.ops.object.light_add(type="AREA", location=loc); l=stage_obj(bpy.context.object); l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color; aim(l,(0,0,1.8))
scene.render.image_settings.file_format="PNG"; scene.render.filepath=PREVIEW_OUT
bpy.ops.render.render(write_still=True)

bpy.ops.object.select_all(action="DESELECT")
for col in groups.values():
    for obj in col.objects: obj.select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects.get("Lantern | one-piece rectangular cabinet")
bpy.ops.export_scene.gltf(filepath=GLB_OUT,export_format="GLB",use_selection=True,export_apply=True,export_yup=True,export_materials="EXPORT",export_cameras=False,export_lights=False)
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print("Lantern reference model exported:", GLB_OUT)
