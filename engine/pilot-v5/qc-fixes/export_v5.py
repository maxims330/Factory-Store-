"""Render one private, audio-locked pilot. Real 3D geometry, offline only.
Hide unrelated sets per shot to reduce CPU render cost. Resume JPEG frames safely.
"""
import os,bpy,json,math
from pathlib import Path
P=Path(bpy.data.filepath).parent
assert Path(bpy.data.filepath).name=='episode-v5-pilot.blend'
s=bpy.context.scene
story=json.loads((P/'scenariusz-v5-timed.json').read_text())
assert story['status']=='voice_checked' and story['publication_allowed'] is False
FPS=18;s.render.fps=FPS
s.render.resolution_x=540;s.render.resolution_y=960
s.eevee.taa_render_samples=int(os.getenv('ASTRO_SAMPLES','6'))
dst=P/'rendered';dst.mkdir(exist_ok=True)
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.use_overwrite=False;s.render.use_placeholder=False;s.render.filepath=str(dst/'frame-')
# Separate actual stage collections; never override per-object mouth/phone visibility.
s.frame_set(1);bpy.context.view_layer.update()
coords={'station':0,'ticket':18,'train':34,'home':69,'final':82,'photo':101}
sets={}
for name in coords:
 c=bpy.data.collections.new('V5 render '+name);s.collection.children.link(c);sets[name]=c
for obj in list(s.objects):
 if obj.type=='CAMERA':continue
 x=obj.matrix_world.translation.x
 name=min(coords,key=lambda k:abs(coords[k]-x))
 if -18<x<13:name='station'
 # Meshes with world-space vertices have an origin at zero; explicitly preserve the memory props.
 if obj.name=='Actual portrait of the twins':name='home'
 if obj.name=='Album photograph':name='final'
 for c in list(obj.users_collection):c.objects.unlink(obj)
 sets[name].objects.link(obj)
# Camera cuts and sample ranges align with the script.
full=math.ceil(story['duration']*FPS)
beats=['station','station','station','train','home','home','home','home','final']
bounds=[1]+[round(l['start']*FPS) for l in story['scenes'][1:]]+[full+1]
ranges=[]
for i,name in enumerate(beats):
 a,b=bounds[i],bounds[i+1]-1
 if i==2:
  mid=(a+b)//2;ranges.extend([(a,mid-1,'station'),(mid,b,'ticket')])
 else:ranges.append((a,b,name))
lo=int(os.getenv('ASTRO_START','1'));hi=min(full,int(os.getenv('ASTRO_END',str(full))))
for a,b,name in ranges:
 a=max(a,lo);b=min(b,hi)
 if a>b:continue
 for k,c in sets.items():c.hide_render=k!=name
 s.frame_start=a;s.frame_end=b
 print('RENDER',name,a,b,FPS,s.render.resolution_x,s.render.resolution_y,flush=True)
 bpy.ops.render.render(animation=True)
