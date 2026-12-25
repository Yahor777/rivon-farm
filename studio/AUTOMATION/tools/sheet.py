import sys
from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=sys.argv[4:]; h=w*16//9; r=-(-len(L)//cols)
W=Image.new('RGB',(w*cols,h*r))
for i,f in enumerate(L): W.paste(Image.open(f).resize((w,h)),(w*(i%cols),h*(i//cols)))
W.save(out)
