import sys, cairo
from scenes import *
times = [float(x) for x in sys.argv[2:]]
cols = 4; sw, sh = W//3, H//3
rows = (len(times)+cols-1)//cols
sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, cols*sw, rows*sh); sc = cairo.Context(sheet)
for i,t in enumerate(times):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    frame(c, t)
    sc.save(); sc.translate((i%cols)*sw, (i//cols)*sh); sc.scale(1/3,1/3); sc.set_source_surface(s,0,0); sc.paint(); sc.restore()
    sc.set_source_rgb(0,0,0); sc.rectangle((i%cols)*sw,(i//cols)*sh,90,34); sc.fill(); sc.set_source_rgb(1,1,1); sc.move_to((i%cols)*sw+6,(i//cols)*sh+26); sc.set_font_size(24); sc.show_text(f"{t:.2f}")
sheet.write_to_png(sys.argv[1])
