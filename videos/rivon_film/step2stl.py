"""STEP -> binary STL (mm, no simplification beyond OCC meshing tolerance). usage: python3 step2stl.py in.step out.stl [lin_tol_mm]"""
import sys
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
r = STEPControl_Reader(); assert r.ReadFile(sys.argv[1]) == 1; r.TransferRoots(); sh = r.OneShape()
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
BRepMesh_IncrementalMesh(sh, tol, False, 0.2, True)
w = StlAPI_Writer(); w.ASCIIMode = False; w.Write(sh, sys.argv[2])
print(sys.argv[2], "written")
