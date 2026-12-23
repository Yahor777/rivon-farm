import sys, bpy, json
from mathutils import Vector
WS="/home/claude/rivon-farm/studio/SCENES/akademia_wood/wood_scenes.py"
a=sys.argv[sys.argv.index("--")+1:]
shot, frame, posefile, out = a[0], int(a[1]), a[2], a[3]
sys.argv=[sys.argv[0],"--",*f"--shot {shot} --start {frame} --still --w 360 --h 640 --spp 12 --out {out}".split()]
g={"__file__":WS,"__name__":"__main__"}
exec(compile(open(WS).read(),WS,"exec"),g)
S=bpy.context.scene; cam=S.camera; foc=cam.data.dof.focus_object
for o in (cam, cam.data, foc):
    o.animation_data_clear()
for i,(loc,tgt,lens) in enumerate(json.load(open(posefile))):
    cam.location=Vector(loc); cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens; foc.location=Vector(tgt)
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    for nm,p in (("corner",(2.29,-3.59,0.0)),("beamC2top",(1.75,-3.0,2.6)),("beamC3top",(1.75,3.0,2.6)),("C1base",(-1.7,-3.0,0)),("eave",(5.4,9.7,6.0))):
        c=world_to_camera_view(S,cam,Vector(p)); print("PROJ",i,nm,round(c.x*1080),round((1-c.y)*1920))
    import os
    from bpy_extras.view3d_utils import region_2d_to_vector_3d
    # ground hits for screen pixels (camera frame corners)
    fr=cam.data.view_frame(scene=S); mw=cam.matrix_world
    for px,py in ((110,1760),(990,1790),(540,1900)):
        u=px/1080; v=1-py/1920
        tl,bl,br,tr_=None,None,None,None
        P=[mw@p for p in fr]  # tr, br, bl, tl
        top=P[3].lerp(P[0],u); bot=P[2].lerp(P[1],u); pt=bot.lerp(top,v)
        d=(pt-cam.location).normalized(); t=-cam.location.z/d.z if d.z<0 else -1
        print("HIT",i,px,py,tuple(round(x,2) for x in (cam.location+d*t)) if t>0 else None)
    if os.environ.get("NORENDER"): continue
    S.render.filepath=f"{out}/pose_{i}.jpg"; bpy.ops.render.render(write_still=True)
