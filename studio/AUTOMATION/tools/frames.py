import sys, bpy
WS="/home/claude/rivon-farm/studio/SCENES/akademia_wood/wood_scenes.py"
a=sys.argv[sys.argv.index("--")+1:]
shot, frames, out, w, h, spp = a[0], [int(x) for x in a[1].split(",")], a[2], a[3], a[4], a[5]
extra = a[6:] 
sys.argv=[sys.argv[0],"--",*f"--shot {shot} --start {frames[0]} --still --w {w} --h {h} --spp {spp} --out {out}".split(), *extra]
g={"__file__":WS,"__name__":"__main__"}
exec(compile(open(WS).read(),WS,"exec"),g)
S=bpy.context.scene
for f in frames[1:]:
    S.frame_set(f); S.render.filepath=f"{out}/{shot}_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
