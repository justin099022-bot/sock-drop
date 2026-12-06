import sys, os, subprocess, cairo
from multiprocessing import Pool
from scenes import *
def render(scene):
    name, a, b = scene
    n = int(round((b - a) * FPS))
    tmp = f'clips/{name}.tmp.mp4'; out = f'clips/{name}.mp4'
    p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r',str(FPS), tmp], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    for i in range(n):
        t = a + i / FPS
        ctx.save(); ctx.set_source_rgb(0,0,0); ctx.paint(); frame(ctx, t); ctx.restore()
        surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); rc = p.wait()
    if rc == 0: os.replace(tmp, out)
    return name, n, rc
if __name__ == '__main__':
    os.makedirs('clips', exist_ok=True)
    only = sys.argv[1:]
    todo = [s for s in SCENES if not only or s[0] in only]
    todo.sort(key=lambda s: -(s[2]-s[1]))
    with Pool(2) as pool:
        for r in pool.imap_unordered(render, todo): print(r, flush=True)
