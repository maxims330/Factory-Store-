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
story=json.loads((OUT/'scenariusz-timed.json').read_text())
s.render.fps=24
duration=story['duration']
s.frame_end=math.ceil(duration*24)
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
# original photo panel has a clear inscription, and a recognizable illustrated version of both sibling looks.
photo=mat('Warm photo paper',(.82,.74,.56));rim=mat('Photo dark frame',(.11,.07,.045))
cube('Photo frame',(deskx,.29,1.82),(.74,.11,.94),rim,.025)
cube('Photo print',(deskx,.226,1.82),(.64,.015,.84),photo,.007)
for dx,sh in [(-.14,teal),(.14,maroon)]:
 cube('Photo torso',(deskx+dx,.206,1.63),(.24,.013,.21),sh,.002)
 cube('Photo head',(deskx+dx,.202,1.83),(.19,.012,.18),skin,.022)
 cube('Photo hair',(deskx+dx,.192,1.93),(.21,.02,.08),hairdark,.018)
 for ex in (-.04,.04):cube('Photo eyes',(deskx+dx+ex,.192,1.85),(.014,.007,.031),black,.003)
text('Photo label','KUBA I OLA',(deskx,.195,1.52),.073,black)
text('Photo inscription','MOJE BLIŹNIAKI',(deskx,.195,1.43),.065,black)
phonebody=mat('Phone graphite',(.014,.016,.018),.28)
screen=mat('Phone caller-screen',(.035,.34,.23),.3,1)
phone=cube('Phone ringing',(deskx-.4,-.31,1.38),(.23,.38,.04),phonebody,.017)
scr=cube('Caller display',(deskx-.4,-.31,1.405),(.204,.35,.01),screen,.012)
d=text('Caller ID','OLA',(deskx-.4,-.29,1.412),.075,white,rot=(0,0,0))
talkarm=part(home,'_Shoulder-1')
handphone=cube('Phone in hand',(0,-.30,-.95),(.20,.05,.34),phonebody,.017,talkarm)
handphone.rotation_euler.x=.25
for o in (phone,scr,d):
 o.hide_render=False;o.keyframe_insert('hide_render',frame=1);o.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*24)-1);o.hide_render=True;o.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*24))
handphone.hide_render=True;handphone.keyframe_insert('hide_render',frame=1);handphone.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*24)-1);handphone.hide_render=False;handphone.keyframe_insert('hide_render',frame=round(story['scenes'][5]['start']*24))

light('Morning sunlight','AREA',(H-2.0,1.9,2.4),650,(1,.72,.42),(H,0,1.6),2.6)
light('Bedroom ambient','AREA',(H+1.5,-4,4.0),570,(.92,.88,.82),(H+.3,0,1.5),4)
# Camera cuts exactly between utterances; each shot eases a few centimetres.
cam.animation_data_clear()
cam.data.animation_data_clear()
def look(frame,loc,target,lens):
 cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.dof.focus_distance=(Vector(target)-Vector(loc)).length
 cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame)
 cam.data.keyframe_insert('lens',frame=frame);cam.data.keyframe_insert('dof.focus_distance',frame=frame)
beats=[
 ((-.7,-8.6,2.55),(.05,-.3,2.22),39),
 ((.20,-6.8,2.5),(.58,-.10,2.05),40),
 ((2.72,-4.55,2.56),(2.36,1.02,2.27),51),
 ((X-.65,-4.55,2.46),(X,.0,2.34),51),
 ((H+.85,-3.85,2.60),(deskx-.40,-.28,1.45),52),
 ((H-.85,-4.2,2.4),(H-.43,-.12,2.30),54),
 ((deskx-.05,-2.8,2.06),(deskx,.12,1.69),65),
 ((H-1.10,-4.1,2.42),(H-.44,-.12,2.22),50)]
frames=[]
for i,(l,(loc,target,lens)) in enumerate(zip(story['scenes'],beats)):
 a=1 if i==0 else max(2,round(l['start']*24))
 b=(round(story['scenes'][i+1]['start']*24)-1 if i+1<len(beats) else s.frame_end)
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
 l=story['scenes'][idx];a=round(l['start']*24);b=round(l['end']*24)
 try:
  h=part(root,'_HeadPivot');arm=part(root,'_Shoulder-1')
 except KeyError:continue
 for f,rx,rz in ([(a,-1.7,-.08),((a+b)//2,-2.13,.12),(b,-1.75,0)] if idx==5 else [(a,-.25,0),((a+b)//2,-.75,.12),(b,-.33,0)]):
  h.rotation_euler.z=rz;h.keyframe_insert('rotation_euler',frame=f)
  arm.rotation_euler.x=rx;arm.keyframe_insert('rotation_euler',frame=f)
# Source is intentionally a staging draft, do not add to active catalogue without review.
s.render.resolution_x=540;s.render.resolution_y=960;s.eevee.taa_render_samples=12
s.frame_set(frames[0])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'episode-v4-staging.blend'))
if os.getenv('ASTRO_KEYFRAMES')=='1':
 for no,f in enumerate(frames):
  s.frame_set(f);s.render.filepath=str(OUT/f'beat-{no:02}.png');bpy.ops.render.render(write_still=True)
