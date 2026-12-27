import bpy, math, random, os, sys
from mathutils import Vector
from math import sin,cos,pi,sqrt
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=24
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.17,.34,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.27
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=-.25
def mat(n,c,rough=.72,em=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
 if em: p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
 return m
def cube(n,l,d,m,b=.018,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Edges','BEVEL');mod.width=b;mod.segments=2
  mod=o.modifiers.new('Normals','WEIGHTED_NORMAL')
 if parent:o.parent=parent
 return o
def empty(n,l=(0,0,0),p=None):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=l
 if p:o.parent=p
 return o
def poly(n,verts,faces,m,parent=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def cyl(n,l,r,depth,m,bev=.025,p=None,vertices=32):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=l);o=bpy.context.object;o.name=n;o.data.materials.append(m)
 if bev:
  mod=o.modifiers.new('Round','BEVEL');mod.width=bev;mod.segments=4
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 for f in o.data.polygons:f.use_smooth=True
 if p:o.parent=p
 return o
def sphere(n,l,d,m,ico=False):
 if ico:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=l)
 else:bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=l)
 o=bpy.context.object;o.name=n;o.dimensions=d;o.data.materials.append(m)
 return o
def curve(n,pts,r,m,parent=None):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=r;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for pt,xyz in zip(sp.points,pts):pt.co=(*xyz,1)
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def text(n,body,loc,size,m,rot=(pi/2,0,0)):
 d=bpy.data.curves.new(n,'FONT');d.body=body;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.002
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;d.materials.append(m);return o
skin=mat('Warm tan skin',(.80,.51,.28));skin2=mat('Warm light',(.91,.70,.47));skin3=mat('Golden brown',(.47,.27,.12))
black=mat('Decal ink',(.012,.009,.012));white=mat('Cotton',(.91,.93,.91));ink=mat('Midnight navy',(.018,.04,.075));denim=mat('Denim',(.055,.105,.18));denimshade=mat('Denim washed',(.105,.18,.27));seam=mat('Thread',(.34,.36,.33));teal=mat('Deep teal hoodie',(.025,.33,.32));tealshade=mat('Teal shadow',(.015,.16,.17));tealhi=mat('Teal seams',(.12,.48,.45));orange=mat('Burnt orange',(.87,.29,.04));orangeShade=mat('Orange shade',(.48,.11,.015));hair=mat('Chestnut hair',(.22,.075,.025));hairhi=mat('Honey brown hair',(.42,.17,.052));hairdark=mat('Deep chestnut',(.075,.025,.014));pink=mat('Lilac fleece',(.43,.19,.68));purple=mat('Dark purple',(.22,.08,.37));blond=mat('Golden blonde',(.68,.42,.12));blondhi=mat('Strand highlight',(.92,.66,.23));cap=mat('Baseball cap',(.11,.18,.36));gold=mat('Metal gold',(.83,.53,.10));grass=mat('Terrain grass',(.15,.43,.09));grass2=mat('Hedges',(.06,.26,.055));grass3=mat('Leaves in sunlight',(.22,.48,.08));treewood=mat('Trunk',(.27,.12,.046));road=mat('Asphalt',(.105,.13,.17));sidewalk=mat('Cement',(.57,.61,.62));curb=mat('Curb',(.74,.77,.77));linen=mat('House siding',(.82,.71,.49));skyblue=mat('House blue',(.20,.42,.57));roof=mat('Roof',(.25,.105,.065));trim=mat('Paint trim',(.87,.9,.88));glass=mat('Window blue',(.04,.18,.28),.25);door=mat('Wood door',(.31,.14,.065));numbers=mat('LED',(.96,.105,.025),.3,1.8);greennum=mat('LED Green',(.04,.76,.26),.3,1.2)
# R6-inspired model. Six rigid principal parts; clothing marks lie on planar body faces.
radius=.41
def fy(x): return -sqrt(max(.02,radius*radius-x*x))-.006
def facial_oval(n,xc,zc,rx,rz,head,m=black):
 verts=[(xc,fy(xc),zc)]+[(xc+rx*cos(k*2*pi/32),fy(xc+rx*cos(k*2*pi/32)),zc+rz*sin(k*2*pi/32)) for k in range(32)]
 return poly(n,verts,[(0,k+1,(k+1)%32+1) for k in range(32)],m,head)
def facial_curve(n,coords,head,r=.012,m=black):
 return curve(n,[(x,fy(x)-.006,z) for x,z in coords],r,m,head)
def strand(name,path,widths,m,p):
 verts=[]
 for k,((x,y,z),(wx,wy)) in enumerate(zip(path,widths)):
  for a in range(6):
   q=2*pi*a/6;verts.append((x+wx*cos(q),y+wy*sin(q),z))
 faces=[tuple(range(6))[::-1]]
 for k in range(len(path)-1):
  for a in range(6):faces.append((k*6+a,k*6+(a+1)%6,(k+1)*6+(a+1)%6,(k+1)*6+a))
 faces.append(tuple((len(path)-1)*6+a for a in range(6)))
 o=poly(name,verts,faces,m,p);mod=o.modifiers.new('Hair soft edges','BEVEL');mod.width=.012;mod.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def avatar(n,pos,shirt,shade,highlight,body_skin,hairstyle='brown',pose=0,rot=0):
 root=empty(n,pos);root.rotation_euler.z=rot
 # R6 torso: wide rectangular prism, two straight arms, two straight legs
 torso=cube(n+'_Torso',(0,0,1.56),(1.04,.55,1.02),shirt,.012,root)
 # classic textured clothing drawn as close-to-surface decals
 cube('Undershirt',(0,-.280,1.84),(.27,.009,.46),white,.002,root)
 cube('Hoodie center seam',(0,-.288,1.51),(.026,.017,1.0),shade,.002,root)
 cube('Zipper pull',(0,-.299,1.77),(.049,.018,.075),gold,.004,root)
 for side in (-1,1):
  # drawstrings and print seams
  cube('Drawstring',(side*.17,-.292,1.93),(.021,.012,.27),white,.002,root)
  curve('Pocket seam',[(side*.11,-.291,1.32),(side*.40,-.291,1.32),(side*.43,-.291,1.15)],.009,shade,root)
  cube('Ribbed hem',(side*.26,-.283,1.10),(.50,.013,.08),shade,.002,root)
  arm=empty(n+f'_Shoulder{side}',(side*.785,0,2.045),root)
  arm.rotation_euler.x=side*pose;arm.rotation_euler.y=side*.035
  cube(n+'_Arm',(0,0,-.405),(.51,.55,.81),shirt,.012,arm)
  cube('Cuff',(0,0,-.855),(.51,.55,.09),shade,.004,arm)
  cube('Skin lower arm',(0,0,-.96),(.51,.55,.122),body_skin,.007,arm)
  # stripes on block sleeve
  pass
  leg=empty(n+f'_Hip{side}',(side*.264,0,1.049),root)
  leg.rotation_euler.x=-side*pose*.60
  cube(n+'_Leg',(0,0,-.41),(.515,.55,.82),denim,.009,leg)
  pass
  curve('Jeans seam',[(side*.20,-.289,-.09),(side*.20,-.289,-.75)],.006,seam,leg)
  # classic shoes printed on the same straight foot silhouette
  cube('Shoe',(0,0,-.905),(.515,.55,.17),ink,.005,leg)
  cube('White outsole',(0,0,-1.015),(.515,.55,.05),white,.002,leg)
  cube('Toe print',(0,-.282,-.925),(.42,.009,.12),white,.002,leg)
  for z in (-.81,-.85):cube('Lace print',(0,-.288,z),(.17,.007,.013),white,.001,leg)
 head=empty(n+'_HeadPivot',(0,0,2.12),root)
 cyl(n+'_Head',(0,0,.39),radius,.72,body_skin,.094,head,vertices=48)
 for side in (-1,1):facial_oval('Classic oval eye',side*.133,.43,.035,.075,head)
 facial_curve('Classic smile',[(x,.30-.057*(1-(x/.14)**2)) for x in [-.14+i*.28/18 for i in range(19)]],head,.015)
 if hairstyle=='brown':
  # chestnut base, layered swept locks with individual low-poly highlights
  cyl('Hair base',(0,.035,.73),.42,.19,hairdark,.04,head,vertices=32)
  for i in range(10):
   x=-.34+i*.074;rise=max(.0,1-abs(x)/.42);path=[(x,.25,.79),(x-.055,.07,.82+rise*.20),(x+.022,-.19,.82+rise*.10),(x+.075,-.35,.62 if i%2==0 else .66)]
   strand('Swept lock',path,[(.092,.12),(.104,.14),(.084,.095),(.007,.006)],hairhi if i%3==0 else hair,head)
  for x in [-.36,.34]:
   strand('Side fringe',[(x,.07,.78),(x,-.12,.64),(x*.95,-.10,.44)],[ (.10,.13),(.082,.10),(.003,.005)],hairdark,head)
 elif hairstyle=='blonde':
  cyl('Hair base',(0,.02,.72),.43,.22,blond,.045,head)
  for i in range(8):
   x=-.34+i*.090;strand('Hair lock',[(x,.14,.78),(x,-.28,.77),(x+.03,-.35,.61)],[ (.095,.12),(.10,.09),(.005,.003)],blondhi if i%2 else blond,head)
  for side in (-1,1):
   strand('Long side hair',[(side*.34,.02,.72),(side*.39,.10,.39),(side*.42,.10,-.04)],[ (.135,.18),(.12,.12),(.015,.02)],blond,head)
 else:
  cyl('Dark hair',(0,.01,.71),.42,.20,hairdark,.04,head)
  cyl('Cap crown',(0,0,.80),.433,.27,cap,.047,head)
  brim=cube('Cap visor',(0,-.37,.715),(.75,.35,.055),cap,.06,head)
  cube('Cap patch',(0,-.405,.83),(.18,.014,.12),white,.01,head)
  # headphones
  for side in (-1,1):
   e=cyl('Ear cup',(side*.445,0,.47),.17,.085,ink,.025,head);e.rotation_euler.y=pi/2
   e=cyl('Ear pad',(side*.49,0,.47),.119,.04,orange,.018,head);e.rotation_euler.y=pi/2
  curve('Headphone band',[(.46*cos(k*pi/24),0,.46+.46*sin(k*pi/24)) for k in range(25)],.042,ink,head)
 return root
# Material and lighting reconstruction: original design based on the approved Astro reference.
random.seed(43)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.85
def tex(m, dark, light, scale=65, dist=.015, stretch=(1,1,1)):
 n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF')
 c=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch;l.new(c.outputs['Generated'],v.inputs[0])
 no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=4;l.new(v.outputs['Vector'],no.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.15;r.color_ramp.elements[0].color=(*dark,1);r.color_ramp.elements[1].position=.85;r.color_ramp.elements[1].color=(*light,1);l.new(no.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.4;b.inputs['Distance'].default_value=dist;l.new(no.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
tex(teal,(.002,.012,.013),(.016,.052,.054),145,.017,(1,1,1))
tex(tealshade,(.003,.015,.017),(.016,.052,.054),110,.012)
tex(denim,(.006,.008,.013),(.033,.035,.045),85,.016,(5,2,8))
tex(denimshade,(.021,.028,.034),(.13,.14,.15),75,.013,(5,2,8))
tex(sidewalk,(.12,.15,.17),(.35,.38,.38),36,.035)
tex(hair,(.010,.003,.001),(.068,.020,.008),35,.009,(5,3,1))
tex(hairhi,(.018,.006,.003),(.105,.029,.010),35,.008,(5,3,1))
tex(hairdark,(.006,.002,.001),(.035,.009,.003),50,.008)
def material_crop(m,name,dark,bright,repeat=2.0):
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.join(OUT,name+'.png'));tex.image.colorspace_settings.name='Non-Color';tex.projection='BOX';tex.projection_blend=.20;tex.extension='REPEAT'
 tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=repeat;l.new(tc.outputs['Generated'],v.inputs[0]);l.new(v.outputs[0],tex.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.0;r.color_ramp.elements[0].color=(*dark,1);r.color_ramp.elements[1].position=1;r.color_ramp.elements[1].color=(*bright,1)
 l.new(tex.outputs['Color'],r.inputs['Fac']);l.new(r.outputs[0],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.23;b.inputs['Distance'].default_value=.013;l.new(tex.outputs['Color'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
material_crop(teal,'hoodie',(.002,.016,.018),(.049,.115,.12),2)
material_crop(denim,'denim',(.006,.008,.013),(.11,.12,.13),1.25)
maroon=mat('Ola wine hoodie',(.20,.045,.065));maroon_dark=mat('Ola red cuffs',(.06,.013,.024))
tex(maroon,(.07,.009,.018),(.25,.05,.07),130,.014);tex(maroon_dark,(.02,.004,.008),(.10,.02,.03),110,.013)
# black-and-white shoe soles, articulated block avatar and much thicker swept hair.
def lock(path,radii,m,p):
 pts=[Vector(x) for x in path];vs=[];n=9
 for i,(pt,(rx,ry)) in enumerate(zip(pts,radii)):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();a=t.cross(Vector((0,0,1)))
  if a.length<.05:a=t.cross(Vector((0,1,0)))
  a.normalize();b=t.cross(a).normalized()
  for k in range(n):
   th=2*pi*k/n;vs.append(tuple(pt+a*(cos(th)*rx)+b*(sin(th)*ry)))
 fs=[tuple(reversed(range(n)))]+[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pts)-1) for k in range(n)]+[tuple((len(pts)-1)*n+k for k in range(n))]
 ob=poly('Layered sweeping sculpted lock',vs,fs,m,p)
 mod=ob.modifiers.new('Curved soft edges','BEVEL');mod.width=.007;mod.segments=2
 ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
def refine_character(root,shirt,shade,variant):
 head=bpy.data.objects[root.name+'_HeadPivot']
 for o in list(head.children):
  if o.name.startswith(('Classic smile','Hair base','Swept lock','Side fringe','Hair lock','Long side hair')):bpy.data.objects.remove(o,do_unlink=True)
 scalp=sphere('Full hair base',(0,.035,.68),(.84,.80,.52),hairdark);scalp.parent=head
 # clusters swept across the forehead, alternated in three depth layers.
 for layer in range(3):
  for i in range(8):
   x=-.36+i*.1; z=.79+.045*layer+.115*sin((i+1)*pi/9); jitter=random.uniform(-.027,.027)
   tipx=x-.14-.05*layer if variant=='brother' else x+.07
   tipz=.61-.024*layer+random.uniform(-.04,.11)
   lock([(x+.15,.15+.04*layer,z+.02),(x+.10,-.03,z+.09),(x+.06,-.27-.025*layer,z),(tipx,-.39-.03*layer,tipz+.08),(tipx-.10 if variant=='brother' else tipx+.05,-.405-.032*layer,tipz)],[(.055,.052),(.11,.065),(.11,.055),(.062,.029),(.003,.003)],(hairhi,hair,hairdark)[(layer+i)%3],head)
 for side in (-1,1):
  for j in range(4):
   x=side*(.29+j*.045); z=.85-j*.067
   lock([(x*.8,.22,z+.035),(x,.055,z),(x*1.12,-.14,z-.07),(x*1.12,-.22,z-.19),(x*.95,-.16,.33+j*.047)],[(.072,.08),(.105,.078),(.09,.059),(.06,.035),(.004,.004)],hair if j%2 else hairdark,head)
 if variant=='sister':
  for side in (-1,1):
   for j in range(4):
    x=side*(.32+j*.039)
    lock([(x*.8,.17,.78),(x,.19,.54),(x*1.1,.20,.18),(x*1.1,.22,-.25),(x*1.03,.22,-.50-j*.03)],[(.10,.13),(.12,.10),(.10,.11),(.07,.06),(.005,.007)],hairhi if j%3==0 else hair,head)
 for side in (-1,1):
  # subtle brows
  facial_curve('Expressive brow',[(side*.08,.55),(side*.15,.58),(side*.22,.54)],head,.014)
 coords=[(-.10,.22),(-.08,.27),(-.04,.295),(.04,.298),(.09,.27),(.115,.23),(.07,.213),(-.07,.213)] if variant=='brother' else [(-.12,.27),(-.07,.24),(0,.23),(.07,.24),(.12,.27)]
 if variant=='brother':
  poly('Worried shaded mouth',[(x,fy(x)-.02,z) for x,z in coords],[tuple(range(len(coords)))],black,head)
  poly('Mouth teeth',[(x,fy(x)-.024,z) for x,z in [(-.07,.235),(-.04,.275),(.038,.277),(.086,.237)]],[(0,1,2,3)],white,head)
 else:facial_curve('Reassuring smile',coords,head,.016)
 # gold rectangular hair barrette, shape not a solid bar
 if variant=='brother':
  for dx,dz,sx,sz in [(0,.039,.18,.018),(0,-.039,.18,.018),(-.084,0,.019,.078),(.084,0,.019,.078)]:
   ob=cube('Gold barrette',(.275+dx,-.49,.71+dz),(sx,.025,sz),gold,.004,head);ob.rotation_euler.y=-.28
 # fabric hood drapes around neck, with shaped opening, zipper teeth and thick drawstrings
 for i in range(36):
  pass
 bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.115,major_segments=40,minor_segments=10,location=(0,.08,2.095))
 hood=bpy.context.object;hood.name='Padded hoodie collar';hood.parent=root;hood.scale=(1.03,.80,.58);hood.data.materials.append(shade)
 for o in list(root.children):
  if o.name.startswith(('Drawstring','Undershirt','Hoodie center seam','Zipper pull')):bpy.data.objects.remove(o,do_unlink=True)
 poly('Shirt triangle',[(-.15,-.282,2.065),(.15,-.282,2.065),(0,-.293,1.78)],[(0,1,2)],white,root)
 zipper=mat('Antique zipper metal',(.54,.55,.49),.30)
 for i in range(45):
  cube('Zip tooth',((-.008 if i%2 else .008),-.288,1.1+i*.019),(.021,.016,.013),zipper,.001,root)
 cube('Zip tab',(0,-.304,1.89),(.045,.018,.09),zipper,.007,root)
 for side in (-1,1):
  curve('Rounded hanging cord',[(side*.24,-.255,2.00),(side*.185,-.294,1.88),(side*.175,-.30,1.73),(side*.16,-.303,1.58)],.014,white,root)
  cube('Cord tip',(side*.16,-.303,1.56),(.027,.027,.063),white,.012,root)
  # hoodie pocket shaped stitching
  curve('Pocket piping',[(side*.075,-.29,1.31),(side*.26,-.29,1.36),(side*.42,-.29,1.18),(side*.43,-.29,1.13)],.007,shade,root)
 return head
hero=avatar('Kuba',(-.92,-.54,.05),teal,tealshade,tealhi,skin,'brown',.06,-.12)
sister=avatar('Ola',(1.04,.04,.05),maroon,maroon_dark,white,skin2,'brown',-.06,.24)
head=refine_character(hero,teal,tealshade,'brother'); head2=refine_character(sister,maroon,maroon_dark,'sister')
head.rotation_euler.z=-.12; head2.rotation_euler.z=-.12
# gesture and ticket
arm=bpy.data.objects['Ola_Shoulder-1'];arm.rotation_euler.x=-.83;arm.rotation_euler.y=.15
bpy.data.objects['Kuba_Shoulder1'].rotation_euler.x=-.42
ticket=mat('Paper ticket',(.86,.78,.62))
tp=cube('Paper train ticket',(0,-.018,-1.035),(.42,.29,.027),ticket,.005,arm);tp.rotation_euler.x=.25
# covered train platform
steel=mat('Charcoal painted train',(.032,.068,.11),.30)
silver=mat('Brushed metal train',(.29,.34,.39),.36)
trimred=mat('Train stripe',(.41,.036,.023)); train_glass=mat('Train night windows',(.045,.13,.20),.22)
litglass=mat('Interior warm light',(.62,.41,.18),.4,.4); amber=mat('Platform lights',(.95,.60,.24),.4,3.8)
yellow=mat('Safety edge',(.8,.52,.025));concrete=mat('Platform coarse concrete',(.23,.24,.25));tex(concrete,(.08,.10,.12),(.39,.40,.41),45,.04)
cube('Long platform slab',(0,0,-.12),(25,7,.25),concrete,.009)
for i in range(-14,15):
 for y in [-1.5,-.4,.7,1.8]:
  cube('Platform tiled sandstone',(i*.83,y,.015),(.80,1.06,.06),sidewalk,.003)
cube('Yellow safety line',(0,2.45,.052),(25,.13,.019),yellow,.002)
cube('Dark rail bed',(0,4.0,-.21),(26,3.2,.30),road,0)
for i in range(-25,26):cube('Track sleeper',(i*.5,4,-.04),(.22,2.05,.14),door,.003)
for y in (3.4,4.6):cube('Steel rail',(0,y,.10),(27,.12,.17),silver,.007)
# car shell integrated windows plus open center door; gap has interior flooring.
for x in [-9,-3.9,3.9,9]:
 cube('Train painted lower skirt',(x,4.2,.58),(5.05,2.95,.80),steel,.05)
 cube('Train carriage belt',(x,4.2,1.14),(5.05,2.98,.20),trimred,.014)
 cube('Train carriage side top',(x,4.2,2.74),(5.05,2.98,.73),silver,.055)
 for k in [-1,0,1]:
  xx=x+k*1.48
  cube('Recess frame',(xx,2.70,1.89),(1.24,.12,1.14),steel,.055)
  cube('Lit railcar window',(xx,2.622,1.91),(1.11,.047,.99),train_glass if k==1 else litglass,.042)
  cube('Window sill',(xx,2.59,1.40),(1.24,.11,.08),silver,.01)
  cube('Window vertical bar',(xx,2.585,1.91),(.042,.035,1),steel,.004)
cube('Open train vestibule floor',(0,4.1,.22),(2.72,2.90,.32),silver,.02)
cube('Open train vestibule ceiling',(0,4.1,3.07),(2.72,2.9,.37),steel,.04)
cube('Vestibule back',(0,5.55,1.7),(2.5,.20,2.82),silver,.01)
cube('Vestibule foot step',(0,2.65,.16),(2.6,.47,.16),silver,.02)
for x in [-1.38,1.38]:cube('Open door surround',(x,2.76,1.73),(.32,.23,2.81),steel,.031)
# readable Polish board along platform with overhead lamps.
for x in [-3.6,3.7,10.5]:
 cube('Canopy column',(x,.91,2.15),(.20,.20,4.3),steel,.02)
 cube('Canopy beam',(x,.0,4.29),(.24,4.3,.22),steel,.016)
 cube('Canopy lamp',(x,-.67,4.14),(1.13,.37,.11),amber,.02)
cube('Canopy roof',(0,.0,4.51),(25,4.35,.20),steel,.016)
cube('Departure sign',(.12,1.04,3.52),(3.65,.17,.68),ink,.045)
text('Departure label','OSTATNIE MIEJSCE',(.12,.94,3.62),.225,white)
text('Departure info','PERON  2     •     23:59',(.12,.938,3.35),.16,amber)
# benches behind camera action, visible extra station detail
for x in [-5.1,5.0]:
 for i in range(4):cube('Bench slat',(x,.45+i*.08,.52),(2.1,.065,.09),door,.008)
 for dx in [-.82,.82]:cube('Bench leg',(x+dx,.59,.24),(.13,.25,.46),steel,.012)
# lighting as in a stylized Roblox short, primarily practical sources, not flat fills.
def light(n,typ,loc,energy,color,target,sz=5):
 d=bpy.data.lights.new(n,typ);d.energy=energy;d.color=color
 if typ=='AREA':d.size=sz
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
light('Station overhead','AREA',(-1.5,-.1,4.09),500,(1,.74,.43),(0,-.4,1.6),3.7)
light('Key front warm','AREA',(-2.2,-4.2,3.6),720,(1,.87,.69),(0,-.3,1.7),3.2)
light('Cool fill','AREA',(3.5,-4,3.7),480,(.36,.62,1),(0,0,1.8),4.3)
light('Train doorway','AREA',(0,3.75,2.80),480,(1,.63,.24),(0,0,1.3),2)
light('Train distant','AREA',(6.0,2,3.5),300,(.31,.55,1),(3,0,1.8),4)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
cam.data.lens=40;cam.location=(-1.95,-5.75,2.24);cam.rotation_euler=(Vector((.12,-.4,1.81))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=8.3;cam.data.dof.aperture_fstop=5.5
s.render.fps=24;s.frame_start=1;s.frame_end=72;s.render.resolution_x=720;s.render.resolution_y=1280
# animate actual shoulder/pivots and camera, not static images
for f,a,b,z in [(1,-.65,-.21,-.07),(28,-.84,-.35,-.19),(48,-.77,-.50,-.25),(72,-.63,-.25,-.09)]:
 arm.rotation_euler.x=a;arm.keyframe_insert('rotation_euler',frame=f)
 h=bpy.data.objects['Kuba_Shoulder1'];h.rotation_euler.x=b;h.keyframe_insert('rotation_euler',frame=f)
 head.rotation_euler.z=z;head.keyframe_insert('rotation_euler',frame=f)
 head2.rotation_euler.z=-.13+.055*sin(f/9);head2.keyframe_insert('rotation_euler',frame=f)
 cam.location=(-.72+.32*(f-1)/71,-8.70+.23*(f-1)/71,2.53);cam.rotation_euler=(Vector((.05,-.4,2.12))-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
s.frame_set(28)
s.render.filepath=os.path.join(OUT,'station-preview-v4.png');bpy.context.preferences.filepaths.save_version=0
if os.getenv('ASTRO_BUILD_ONLY')!='1':
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'station-v4-final-source.blend'));bpy.ops.render.render(write_still=True)
