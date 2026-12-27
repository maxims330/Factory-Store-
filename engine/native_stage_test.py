"""Technical camera and character animation sample. Existing V6 asset is not an approved film."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear()
s.frame_start=1;s.frame_end=90;s.render.fps=30;s.render.fps_base=1
# One continuous 3D dolly. Wider initial framing shows the station, tracks,
# actors and their surroundings; ending frame gradually becomes a two-shot.
for f,pos,target,lens in [
    (1,(-4.3,-9.6,4.2),(0.1,0.2,1.8),36),
    (45,(-2.2,-7.2,3.8),(0.0,0.2,1.75),37),
    (90,(-.65,-5.5,2.95),(0.0,0.1,1.7),39)]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    for data in ['location','rotation_euler']:cam.keyframe_insert(data,frame=f)
    cam.data.keyframe_insert('lens',frame=f)
# Reactions stage over real time. Original geometry stays unchanged.
for name,poses in [
 ('Kuba_HeadPivot',[(1,(0,0,0)),(23,(.03,.04,.16)),(44,(-.06,.02,.22)),(68,(.06,-.02,.08)),(90,(0,0,0))]),
 ('Ola_HeadPivot',[(1,(0,0,-.12)),(20,(.04,.02,-.16)),(42,(-.03,.02,-.09)),(60,(.04,.03,-.05)),(90,(0,0,-.12))]),
 ('Ola_Shoulder-1',[(1,(0,.02,0)),(24,(-.34,.1,.08)),(45,(-.67,.13,.18)),(63,(-.35,.04,.06)),(90,(0,.02,0))])]:
    obj=bpy.data.objects.get(name)
    if not obj:continue
    obj.animation_data_clear()
    for f,rot in poses:
        obj.rotation_euler=rot;obj.keyframe_insert('rotation_euler',frame=f)
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()))
