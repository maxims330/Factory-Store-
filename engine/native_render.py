"""Native Blender animation renderer; no image-to-video, frame interpolation or looping.
Run: blender -b scene.blend -t 6 --python native_render.py -- --output render --start 1 --end 120
The .blend owns all actors, camera cuts, geometry, animation, lighting and timing.
"""
import argparse, bpy, hashlib, json, os, sys, time
from pathlib import Path
from mathutils import Vector

def parse():
    p=argparse.ArgumentParser()
    p.add_argument('--output',required=True)
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    p.add_argument('--width',type=int,default=540)
    p.add_argument('--height',type=int,default=960)
    p.add_argument('--samples',type=int,default=8)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run():
    a=parse()
    if not bpy.data.filepath:raise ValueError('Saved 3D scene required')
    source=Path(bpy.data.filepath).resolve()
    s=bpy.context.scene
    first=s.frame_start if a.start is None else a.start
    last=s.frame_end if a.end is None else a.end
    if not s.frame_start<=first<last<=s.frame_end:raise ValueError('Invalid native frame range')
    fps=s.render.fps/s.render.fps_base
    if fps not in (24,25,30,50,60):raise ValueError('Use native cinematic fps')
    if a.width<180 or a.height<320 or a.width*16!=a.height*9:raise ValueError('Vertical 9:16 resolution required')
    animated=[o for o in s.objects if o.animation_data and (o.animation_data.action or o.animation_data.nla_tracks)]
    cameras=[o for o in s.objects if o.type=='CAMERA']
    actor_motion=[o for o in animated if o.type!='CAMERA' and o.type!='LIGHT']
    if not cameras or not actor_motion:raise ValueError('Scene needs animated actors and a real camera')
    out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('Use a new empty render directory')
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=a.samples
    s.cycles.use_denoising=False
    s.cycles.use_animated_seed=False
    s.render.resolution_x=a.width;s.render.resolution_y=a.height;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=15;s.render.use_file_extension=True
    s.render.use_overwrite=True;s.render.use_placeholder=False
    frames=[];camera_samples=[]
    t=time.monotonic()
    for f in range(first,last+1):
        s.frame_set(f);bpy.context.view_layer.update()
        if not s.camera:raise ValueError('No active camera at frame '+str(f))
        p=out/f'{f:06d}.png'
        s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
        if not p.is_file():raise RuntimeError('Missing native render '+str(f))
        frames.append({'frame':f,'sha256':digest(p)})
        camera_samples.append({'frame':f,'camera':s.camera.name, 'location':[round(x,4) for x in s.camera.matrix_world.translation], 'rotation':[round(x,4) for x in s.camera.matrix_world.to_quaternion()]})
    unique=len({f['sha256'] for f in frames})
    report={'source':source.name,'source_sha256':digest(source),'render_engine':'Blender Cycles CPU','width':a.width,'height':a.height,'native_fps':fps,'first_frame':first,'last_frame':last,'frames':len(frames),'distinct_file_hashes':unique,'camera_count':len(cameras),'animated_objects':[o.name for o in animated], 'actor_motion_objects':[o.name for o in actor_motion], 'camera_samples':camera_samples,'render_time_seconds':round(time.monotonic()-t,2),'source_frames':frames,'visual_review':'pending','publication_allowed':False}
    # Hashes confirm unique encoded PNGs, not necessarily perceptually different images.
    report['technical_qc']='pass' if unique==len(frames) else 'review'
    (out/'native-qc.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print('NATIVE_RENDER_COMPLETE',json.dumps({k:v for k,v in report.items() if k not in ('source_frames','camera_samples','animated_objects','actor_motion_objects')}),flush=True)
if __name__=='__main__':run()
