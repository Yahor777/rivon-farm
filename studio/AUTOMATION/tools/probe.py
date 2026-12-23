import sys, bpy
from mathutils import Vector
WS="/home/claude/rivon-farm/studio/SCENES/akademia_wood/wood_scenes.py"
shot=sys.argv[sys.argv.index("--")+1]
sys.argv=[sys.argv[0],"--",*"--shot {} --out /tmp/pr --tags /home/claude/work/{}_tags.json".format(shot,shot).split()]
g={"__file__":WS,"__name__":"__main__"}
try:
    exec(compile(open(WS).read(),WS,"exec"),g)
except SystemExit:
    pass
def bb(objs):
    import numpy as np
    P=[]
    for o in objs:
        if o.type!="MESH" or o.hide_render: continue
        for c in o.bound_box: P.append(o.matrix_world@Vector(c))
    import numpy as np; P=np.array(P); return P.min(0).round(2),P.max(0).round(2)
print("PERGOLA", bb(bpy.data.collections["PERGOLA"].all_objects) if "PERGOLA" in bpy.data.collections else None)
for pre in ("x_house","tbl","bench"):
    obs=[o for o in bpy.data.objects if o.name.startswith(pre)]
    if obs: print(pre, bb(obs))
for o in bpy.data.collections["PERGOLA"].all_objects:
    if o.type=="MESH" and ("BEAM" in o.name.upper() or "POST" in o.name.upper() or "RAFT" in o.name.upper()):
        mn,mx=bb([o]); print(" ",o.name,mn,mx)
