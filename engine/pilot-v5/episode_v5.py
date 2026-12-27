"""V4 animated staging draft: separate sets, persistent character hierarchy, audio-bound cuts.
Run blender -b -t 7 --python episode.py. Preview keyframes are optional (ASTRO_KEYFRAMES=1).
No publishing. No music. Audio import in the final edit after review.
"""
import os,json,math,runpy
from pathlib import Path
from mathutils import Vector
os.environ['ASTRO_BUILD_ONLY']='1'
OUT=Path(__file__).parent.resolve()
globals().update({k:v for k,v in runpy.run_path(str(OUT/'station.py')).items() if not k.startswith('__')})
OUT=Path(OUT)
story=json.loads((OUT/'scenariusz-v5-timed.json').read_text())
assert story['status']=='voice_checked' and not story['publication_allowed']
qc=json.loads((OUT/'dialogue-v5-qc.json').read_text()); assert all(x['exact'] for x in qc)
# consistent native 18 fps pilot, no frame duplication masquerading as motion
FPS=18
s.render.fps=FPS
duration=story['duration']
s.frame_end=math.ceil(duration*FPS)
s.frame_start=1

def duplicate(root,name,location):
 def rec(old,parent=None):
  obj=old.copy();obj.name=name+'_'+old.name;obj.animation_data_clear();s.collection.objects.link(obj)
  obj.parent=parent
  for kid in old.children:rec(kid,obj)
  return obj
 p=rec(root);p.location=location;return p
def part(root,suffix):
 for obj in root.children_recursive:
  if obj.name.endswith(suffix):return obj
 raise KeyError(suffix)
# conductor, original uniform and cap, no face identity confusion
conductor=avatar('Konduktor',(2.55,1.14,.05),ink,steel,white,skin3,'cap',0,.12)
c_head=bpy.data.objects['Konduktor_HeadPivot']
for o in list(c_head.children):
 if o.name.startswith(('Ear cup','Ear pad','Headphone band','Cap patch','Classic smile')):bpy.data.objects.remove(o,do_unlink=True)
facial_curve('Conductor neutral mouth',[(-.10,.265),(0,.265),(.10,.265)],c_head,.013)
cube('Cap badge',(0,-.44,.83),(.10,.022,.10),gold,.018,c_head)
for o in list(conductor.children):
 if o.name.startswith(('Drawstring','Hoodie center seam','Zipper pull','Pocket seam','Ribbed hem','Undershirt')):bpy.data.objects.remove(o,do_unlink=True)
poly('White shirt collar',[(0,-.285,1.77),(-.19,-.285,2.035),(.19,-.285,2.035)],[(0,1,2)],white,conductor)
cube('Black necktie',(0,-.294,1.87),(.085,.021,.31),black,.007,conductor)
for side in ('-1','1'):
 a=bpy.data.objects['Konduktor_Shoulder'+side]
 cube('Gold epaulette',(0,0,-.04),(.43,.48,.075),gold,.012,a)
cube('Conductor belt',(0,-.29,1.13),(.96,.025,.10),black,.008,conductor)
cube('Belt buckle',(0,-.31,1.13),(.15,.024,.10),gold,.012,conductor)
cube('Conductor badge',(-.29,-.29,1.88),(.11,.014,.1),gold,.009,conductor)
c_arm=bpy.data.objects['Konduktor_Shoulder-1'];c_arm.rotation_euler.x=-.8
ticket_panel=cube('Ticket inspection card',(-.02,-.25,-.96),(.40,.06,.22),ticket,.005,c_arm)
# full ticket insert, separate stage so tiny lettering is not falsely implied
T=18
cube('Ticket closeup backing',(T,0,1.45),(3.1,.10,2.14),ticket,.048)
cube('Ticket top band',(T,-.062,2.23),(2.95,.022,.26),ink,.004)
text('Ticket title','BILET NOCNY',(T,-.078,2.23),.19,white)
text('Ticket price heading','CENA:',(T,-.078,1.88),.22,black)
text('Ticket price1','WSZYSTKIE WSPOMNIENIA',(T,-.078,1.54),.12,black)
text('Ticket price2','O OSOBIE POZOSTAWIONEJ',(T,-.078,1.28),.12,black)
text('Ticket price3','NA PERONIE',(T,-.078,1.03),.17,black)
light('Ticket closeup','AREA',(T,-2.8,3.8),460,(1,.86,.61),(T,0,1.5),4)

# Stage selected location and persistent characters in the train; distant sets isolate their lights.
X=34
k_train=duplicate(hero,'Pociag',(X,0,.70));k_train.rotation_euler=(0,0,-.3)
for side in ('-1','1'):
 leg=part(k_train,'_Hip'+side);leg.rotation_euler.x=-1.52
# seat height aligned with pelvis; floor, realistic carriage surfaces and seat
seat=mat('Train dark blue fabric',(.023,.055,.11));tex(seat,(.01,.018,.04),(.037,.081,.14),115,.012)
cube('Carriage interior floor',(X,0,-.08),(9,8,.16),concrete,.008)
cube('Carriage wall',(X,2.4,1.9),(9,.20,3.8),silver,.01)
for xx in [X-3,X,X+3]:
 cube('Window frame',(xx,2.28,2.15),(2.36,.1,1.6),steel,.05)
 cube('Dim blue exterior',(xx,2.20,2.15),(2.16,.045,1.42),train_glass,.03)
 cube('Night blue light strip',(xx,2.17,1.49),(2.12,.025,.10),litglass,.01)
 for q in range(3):
  st=cube('Passing blur',(xx-.8+q*.5,2.168,2.16+q*.14),(.32,.021,.05),amber,.002)
  for f,t in [(1,-.8),(s.frame_end,.8)]:st.location.x=xx+t+q*.15;st.keyframe_insert('location',frame=f)
for dx in [-2.4,0,2.4]:
 cube('Rail seat pad',(X+dx,.20,1.04),(1.6,.95,.20),seat,.075)
 cube('Rail seat back',(X+dx,.64,1.87),(1.6,.22,1.60),seat,.08)
cube('Carriage ceiling',(X,0,3.82),(9,7,.16),silver,.01)
for dx in [-2,2]:cube('Carriage fluorescent',(X+dx,-.1,3.68),(2.25,.25,.07),litglass,.014)
light('Rail car practical','AREA',(X,-1.7,3.55),720,(.83,.9,1),(X,0,1.75),3)
light('Train night window','AREA',(X,2.1,2.55),390,(.36,.54,1),(X,0,1.65),3.0)
# Change train hero seated height: leg swing leaves feet near floor, seated torso close to chair.
k_train.location.z=-.03
# home set at X+35; morning golden light, bed, desk, framed picture and phone.
H=69
home=duplicate(hero,'Dom',(H-.55,-.12,.05));home.rotation_euler.z=.22
wall=mat('Warm bedroom wall',(.51,.43,.33));wood=mat('Oak desk',(.24,.12,.05));tex(wood,(.085,.035,.01),(.40,.22,.07),27,.016,(3,1,7))
morning=mat('Dawn window',(.47,.67,.87),.35,.8)
cube('Bedroom floor',(H,0,-.08),(8,9,.16),wood,.008)
cube('Room wall',(H,2.35,1.9),(8,.18,3.8),wall,.008)
cube('Window frame',(H-2.0,2.23,2.17),(2.15,.12,1.75),white,.026)
cube('Dawn sky',(H-2.0,2.15,2.17),(1.94,.04,1.54),morning,.014)
for z in [1.50,2.10,2.85]:cube('Window frame horizontal',(H-2,2.11,z),(1.98,.036,.055),white,.003)
cube('Window vertical',(H-2.0,2.11,2.17),(.055,.035,1.54),white,.003)
cube('Bed frame',(H-2.8,.85,.39),(2.0,2.8,.65),wood,.04)
cube('Mattress',(H-2.8,.85,.80),(1.9,2.7,.32),white,.06)
cube('Folded navy duvet',(H-2.8,.28,1.01),(1.82,1.6,.14),seat,.045)
cube('Pillow',(H-2.8,1.75,1.02),(1.35,.64,.20),white,.075)
deskx=H+1.23
cube('Writing desk',(deskx,.04,1.27),(1.42,.88,.14),wood,.025)
for dx in (-.58,.58):
 for y in (-.27,.35):cube('Desk leg',(deskx+dx,y,.63),(.10,.10,1.22),wood,.011)
# Photo frame: renders matching sibling avatars on a separate earlier birthday set.
photo=mat('Warm photo paper',(.82,.74,.56));rim=mat('Photo dark frame',(.11,.07,.045))
cube('Photo frame',(deskx,.29,1.82),(.74,.11,.94),rim,.025)
cube('Photo print',(deskx,.226,1.82),(.64,.015,.84),photo,.007)
# Construct original photo in-camera. Image material uses private generated render, not external content.
photo_k=duplicate(hero,'FotografiaKuba',(101-.54,0,.03));photo_o=duplicate(sister,'FotografiaOla',(101+.56,0,.03))
photo_k.rotation_euler.z=.04;photo_o.rotation_euler.z=-.05
for r in (photo_k,photo_o):
 h=part(r,'_HeadPivot')
 for o in list(h.children):
  if 'Worried shaded mouth' in o.name or 'Mouth teeth' in o.name or 'Reassuring smile' in o.name:bpy.data.objects.remove(o,do_unlink=True)
 facial_curve('Family photo smile',[(-.11,.29),(-.057,.248),(0,.239),(.057,.248),(.11,.29)],h,.016)
 for side in ('-1','1'):
  arm=part(r,'_Shoulder'+side);arm.rotation_euler=(0,int(side)*.025,0)
photo_wall=mat('Photo warm studio',(.38,.24,.14))
cube('Photo memory backdrop',(101,2.1,1.9),(5,.2,3.8),photo_wall,.03)
cube('Photo cake table',(101,-.48,.93),(1.24,.75,.12),wood,.03)
cake=mat('Cake icing',(.8,.45,.43));cyl('Birthday cake',(101,-.48,1.12),.34,.26,cake,.04)
for k in range(5):cube('Birthday candle',(101+(k-2)*.10,-.49,1.34),(.026,.026,.13),white,.008)
light('Photo light','AREA',(101,-3.0,4.0),680,(1,.79,.60),(101,0,1.8),3.0)
light('Photo fill','AREA',(103,-2.5,2.4),360,(.67,.82,1),(101,0,1.8),2.6)
photocam=bpy.data.objects.new('Family photo camera',bpy.data.cameras.new('Family photo camera'));s.collection.objects.link(photocam);photocam.location=(101,-5.7,2.23);photocam.rotation_euler=(Vector((101,0,1.91))-photocam.location).to_track_quat('-Z','Y').to_euler();photocam.data.lens=37
oldcam=s.camera;old_x,old_y=s.render.resolution_x,s.render.resolution_y
s.camera=photocam;s.render.resolution_x=720;s.render.resolution_y=720;s.eevee.taa_render_samples=16
s.render.filepath=str(OUT/'family-photo-v5.png');bpy.ops.render.render(write_still=True)
s.camera=oldcam;s.render.resolution_x=old_x;s.render.resolution_y=old_y
imgmat=mat('Photographic memory texture',(.75,.75,.75));nodes=imgmat.node_tree.nodes;links=imgmat.node_tree.links;teximg=nodes.new('ShaderNodeTexImage');teximg.image=bpy.data.images.load(str(OUT/'family-photo-v5.png'));links.new(teximg.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
# vertical image with explicit uniform UV. Photo print below it remains as margin.
verts=[(deskx-.305,.202,1.57),(deskx+.305,.202,1.57),(deskx+.305,.202,2.18),(deskx-.305,.202,2.18)]
panel=poly('Actual portrait of the twins',verts,[(0,1,2,3)],imgmat)
uv=panel.data.uv_layers.new(name='PhotoUV')
for idx,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[idx].uv=v
text('Photo label','KUBA I OLA',(deskx,.195,1.52),.073,black)
text('Photo inscription','MOJE DZIECI',(deskx,.195,1.43),.065,black)
phonebody=mat('Phone graphite',(.014,.016,.018),.28)
screen=mat('Phone caller-screen',(.035,.34,.23),.3,1)
phone=cube('Phone ringing',(deskx-.4,-.31,1.38),(.23,.38,.04),phonebody,.017)
scr=cube('Caller display',(deskx-.4,-.31,1.405),(.204,.35,.01),screen,.012)
d=text('Caller ID','OLA',(deskx-.4,-.29,1.412),.075,white,rot=(0,0,0))
talkarm=part(home,'_Shoulder-1')
handphone=cube('Phone in hand',(0,-.30,-.95),(.20,.05,.34),phonebody,.017,talkarm)
handphone.rotation_euler.x=.25
for o in (phone,scr,d):
 o.hide_render=False;o.keyframe_insert('hide_render',frame=1);o.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*FPS)-1);o.hide_render=True;o.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*FPS))
handphone.hide_render=True;handphone.keyframe_insert('hide_render',frame=1);handphone.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*FPS)-1);handphone.hide_render=False;handphone.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*FPS))

light('Morning sunlight','AREA',(H-2.0,1.9,2.4),650,(1,.72,.42),(H,0,1.6),2.6)
light('Bedroom ambient','AREA',(H+1.5,-4,4.0),570,(.92,.88,.82),(H+.3,0,1.5),4)
# Final resolution in living room, same models. Afternoon warmer illumination.
A=82
k_final=duplicate(hero,'AlbumKuba',(A-.77,0,.05));o_final=duplicate(sister,'AlbumOla',(A+.78,.04,.05))
k_final.rotation_euler.z=.17;o_final.rotation_euler.z=-.19
kf_head=part(k_final,'_HeadPivot')
for ob in list(kf_head.children):
 if 'Worried shaded mouth' in ob.name or 'Mouth teeth' in ob.name:bpy.data.objects.remove(ob,do_unlink=True)
facial_curve('Resolution smile',[(-.11,.29),(-.06,.25),(0,.24),(.06,.25),(.11,.29)],kf_head,.017)
cube('Living room floor',(A,0,-.08),(8,7,.16),wood,.008)
cube('Living room wall',(A,2.35,1.9),(8,.18,3.8),wall,.008)
cube('Family room window',(A,2.24,2.30),(2.8,.14,1.5),white,.04)
cube('Family room sunny view',(A,2.15,2.30),(2.55,.02,1.23),morning,.01)
for y in (1.72,2.30,2.88):cube('Window horizontal',(A,2.10,y),(2.55,.035,.055),white,.003)
cube('Family room window mid',(A,2.10,2.30),(.055,.035,1.23),white,.003)
cube('Album table',(A,-.50,1.06),(1.9,1.0,.13),wood,.038)
for dx in (-.77,.77):
 for y in (-.87,-.13):cube('Album table leg',(A+dx,y,.5),(.12,.12,1.0),wood,.013)
cube('Family album cover',(A,-.43,1.16),(1.0,.52,.06),tealshade,.018)
for side in (-1,1):
 ob=cube('Album pages',(A+side*.24,-.43,1.21),(.49,.49,.038),photo,.008)
 ob.rotation_euler.y=side*.09
# use matching earlier photograph on the album
verts=[(A-.39,-.63,1.244),(A-.08,-.63,1.244),(A-.08,-.32,1.244),(A-.39,-.32,1.244)]
pp=poly('Album photograph',verts,[(0,1,2,3)],imgmat);uv=pp.data.uv_layers.new(name='PhotoUV')
for idx,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[idx].uv=v
light('Afternoon warm sun','AREA',(A-1.6,-2.5,3.5),850,(1,.72,.44),(A,0,1.8),3.6)
light('Afternoon soft fill','AREA',(A+2,-3.1,3.2),480,(.70,.84,1),(A,0,1.8),4.4)
# Camera cuts exactly between utterances; each shot eases a few centimetres.
cam.animation_data_clear()
cam.data.animation_data_clear()
def look(frame,loc,target,lens):
 cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.dof.focus_distance=(Vector(target)-Vector(loc)).length
 cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame)
 cam.data.keyframe_insert('lens',frame=frame);cam.data.keyframe_insert('dof.focus_distance',frame=frame)
beats=[
 ((-.65,-9.2,2.65),(.05,-.3,2.10),38),
 ((.66,-6.25,2.48),(.82,-.10,2.10),43),
 ((2.72,-4.55,2.56),(2.36,1.02,2.27),51),
 ((X-.65,-4.55,2.46),(X,.0,2.34),51),
 ((H+.83,-2.60,2.80),(deskx-.40,-.28,1.42),51),
 ((H-.85,-4.2,2.4),(H-.43,-.12,2.30),54),
 ((deskx-.05,-2.8,2.06),(deskx,.12,1.69),65),
 ((H-1.10,-4.1,2.42),(H-.44,-.12,2.22),50),
 ((A-.35,-7.2,2.65),(A,-.16,1.90),39)]
frames=[]
for i,(l,(loc,target,lens)) in enumerate(zip(story['scenes'],beats)):
 a=1 if i==0 else max(2,round(l['start']*FPS))
 b=(round(story['scenes'][i+1]['start']*FPS)-1 if i+1<len(beats) else s.frame_end)
 if i==2:
  mid=(a+b)//2
  look(a,loc,target,lens);look(mid-1,(loc[0]+.10,loc[1]+.09,loc[2]),target,lens)
  look(mid,(T,-5.5,1.5),(T,0,1.5),36);look(b,(T,-5.4,1.5),(T,0,1.5),36)
 else:
  look(a,loc,target,lens);look(b,(loc[0]+.10,loc[1]+.09,loc[2]),target,lens)
 frames.append((a+b)//2)
# jump between shots is one frame; linear within the shot.
for datablock in (cam,cam.data):
 if datablock.animation_data and datablock.animation_data.action:
  for fc in datablock.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
# gestures timed to speech. Preserve fixed identities and no variant face substitution across the sets.
for root,tag,idx in [(sister,'Ola',1),(conductor,'Konduktor',2),(k_train,'Kuba',3),(home,'Kuba',5),(home,'Kuba',7)]:
 l=story['scenes'][idx];a=round(l['start']*FPS);b=round(l['end']*FPS)
 try:
  h=part(root,'_HeadPivot');arm=part(root,'_Shoulder-1')
 except KeyError:continue
 for f,rx,rz in ([(a,-1.7,-.08),((a+b)//2,-2.13,.12),(b,-1.75,0)] if idx==5 else [(a,-.25,0),((a+b)//2,-.75,.12),(b,-.33,0)]):
  h.rotation_euler.z=rz;h.keyframe_insert('rotation_euler',frame=f)
  arm.rotation_euler.x=rx;arm.keyframe_insert('rotation_euler',frame=f)
# Select speaker for on-screen speech; narrated voiceover keeps mouths still.
def set_mouth_state(head,base_a,base_b,idx):
 line=story['scenes'][idx];start=round(line['start']*FPS);end=round(line['end']*FPS)
 old=[o for o in head.children if any(n in o.name for n in ('Reassuring smile','Worried shaded mouth','Mouth teeth','Conductor neutral mouth','Classic smile'))]
 # Closed and open decal mouths on the same curved surface.
 coords=[(-.09,.23),(-.075,.29),(0,.32),(.075,.29),(.09,.23),(.04,.205),(-.04,.205)]
 op=poly('Speech open mouth',[(x,fy(x)-.025,z) for x,z in coords],[tuple(range(len(coords)))],black,head)
 def vis(obj,f,visible):
  obj.hide_render=not visible;obj.keyframe_insert('hide_render',frame=f)
 vis(op,1,False)
 for obj in old:vis(obj,1,True)
 # Vowel-like small opening is driven by actual ASR word timing, not a random animation.
 for w in qc[idx]['words']:
  a=max(start,round(w['start']*FPS));b=min(end,round(w['end']*FPS))
  if b<a+1:continue
  vis(op,a,True);vis(op,b,False)
  for obj in old:vis(obj,a,False);vis(obj,b,True)
 for obj in [op]+old:
  if obj.animation_data and obj.animation_data.action:
   for fc in obj.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='CONSTANT'
for root,idx in [(sister,1),(conductor,2),(home,5)]:set_mouth_state(part(root,'_HeadPivot'),0,0,idx)
# gestures in the final scene: lean towards the album, exchange a glance.
l=story['scenes'][8];a=round(l['start']*FPS);b=round(l['end']*FPS)
for root,sgn in [(k_final,1),(o_final,-1)]:
 h=part(root,'_HeadPivot');arm=part(root,'_Shoulder-1' if sgn==-1 else '_Shoulder1')
 for f,rx,rz in [(a,-.25,sgn*.06),(a+(b-a)//3,-.67,sgn*.12),(a+(b-a)*2//3,-.85,sgn*.22),(b,-.34,sgn*.1)]:
  arm.rotation_euler.x=rx;arm.keyframe_insert('rotation_euler',frame=f)
  h.rotation_euler.z=rz;h.rotation_euler.x=.09;h.keyframe_insert('rotation_euler',frame=f)
# Start the train exterior-moving practicals only during the ride.
# Source is intentionally a staging draft, do not add to active catalogue without review.
s.render.resolution_x=540;s.render.resolution_y=960;s.eevee.taa_render_samples=6
s.frame_set(frames[0])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'episode-v5-pilot.blend'))
if os.getenv('ASTRO_KEYFRAMES')=='1':
 for no,f in enumerate(frames):
  s.frame_set(f);s.render.filepath=str(OUT/f'beat-v5-{no:02}.png');bpy.ops.render.render(write_still=True)
